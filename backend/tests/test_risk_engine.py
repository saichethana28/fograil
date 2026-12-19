import pytest

from src.risk_engine import (
    calculate_connection_risk,
    classify_risk,
)


def test_risk_classification():
    assert classify_risk(0.80) == "SAFE"
    assert classify_risk(0.70) == "SAFE"
    assert classify_risk(0.50) == "AT_RISK"
    assert classify_risk(0.35) == "AT_RISK"
    assert classify_risk(0.20) == "CRITICAL"


def test_simulation_returns_expected_fields():
    result = calculate_connection_risk(
        scheduled_arrival_min=600,
        scheduled_departure_min=645,
        base_transfer_min=15,
        platform_change_min=5,
        current_delay_min=5,
        delay_uncertainty_min=10,
        fog_index=0.7,
        stale_minutes=15,
    )

    expected_fields = {
        "connection_probability",
        "risk_status",
        "p10_arrival_min",
        "p50_arrival_min",
        "p90_arrival_min",
        "estimated_arrival_min",
        "transfer_time_min",
        "departure_deadline_min",
        "simulation_count",
        "assumptions",
    }

    assert expected_fields.issubset(result.keys())
    assert 0 <= result["connection_probability"] <= 1
    assert result["simulation_count"] == 2000


def test_simulation_is_reproducible():
    args = {
        "scheduled_arrival_min": 600,
        "scheduled_departure_min": 645,
        "base_transfer_min": 15,
        "platform_change_min": 5,
        "fog_index": 0.7,
        "stale_minutes": 15,
    }

    first = calculate_connection_risk(**args)
    second = calculate_connection_risk(**args)

    assert first == second


def test_transfer_time_includes_mobility_factor():
    result = calculate_connection_risk(
        scheduled_arrival_min=600,
        scheduled_departure_min=645,
        base_transfer_min=15,
        platform_change_min=5,
        mobility_factor=1.8,
    )

    assert result["transfer_time_min"] == 32.0


def test_stale_telemetry_increases_uncertainty():
    fresh = calculate_connection_risk(
        scheduled_arrival_min=600,
        scheduled_departure_min=645,
        base_transfer_min=15,
        delay_uncertainty_min=10,
        stale_minutes=0,
    )

    stale = calculate_connection_risk(
        scheduled_arrival_min=600,
        scheduled_departure_min=645,
        base_transfer_min=15,
        delay_uncertainty_min=10,
        stale_minutes=60,
    )

    assert (
        stale["assumptions"]["effective_uncertainty_min"]
        > fresh["assumptions"]["effective_uncertainty_min"]
    )


@pytest.mark.parametrize(
    "overrides",
    [
        {"base_transfer_min": -1},
        {"platform_change_min": -1},
        {"mobility_factor": 0},
        {"delay_uncertainty_min": -1},
        {"stale_minutes": -1},
        {"fog_index": 1.5},
        {"simulation_count": 0},
        {"scheduled_arrival_min": float("nan")},
    ],
)
def test_invalid_inputs_are_rejected(overrides):
    args = {
        "scheduled_arrival_min": 600,
        "scheduled_departure_min": 645,
        "base_transfer_min": 15,
    }
    args.update(overrides)

    with pytest.raises(ValueError):
        calculate_connection_risk(**args)


def test_increasing_fog_does_not_increase_connection_probability():
    args = {
        "scheduled_arrival_min": 600,
        "scheduled_departure_min": 645,
        "base_transfer_min": 15,
        "current_delay_min": 5,
        "delay_uncertainty_min": 10,
        "stale_minutes": 15,
        "simulation_count": 20000,
        "seed": 42,
    }

    low_fog = calculate_connection_risk(**args, fog_index=0.2)
    medium_fog = calculate_connection_risk(**args, fog_index=0.7)
    high_fog = calculate_connection_risk(**args, fog_index=1.0)

    assert (
        low_fog["connection_probability"]
        >= medium_fog["connection_probability"]
        >= high_fog["connection_probability"]
    )


def test_impossible_connection_has_zero_probability():
    result = calculate_connection_risk(
        scheduled_arrival_min=630,
        scheduled_departure_min=645,
        base_transfer_min=15,
        platform_change_min=5,
        current_delay_min=0,
        delay_uncertainty_min=10,
        fog_index=0.7,
        simulation_count=2000,
        seed=42,
    )

    assert result["connection_probability"] == 0.0
    assert result["risk_status"] == "CRITICAL"


def test_simulated_arrivals_never_precede_scheduled_arrival():
    result = calculate_connection_risk(
        scheduled_arrival_min=600,
        scheduled_departure_min=645,
        base_transfer_min=15,
        current_delay_min=0,
        delay_uncertainty_min=10,
        fog_index=0,
        simulation_count=2000,
        seed=42,
    )

    assert result["p10_arrival_min"] >= 600
