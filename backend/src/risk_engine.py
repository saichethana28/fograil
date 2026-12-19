
import math
import random
from statistics import mean


RISK_THRESHOLDS = {
    "SAFE": 0.70,
    "AT_RISK": 0.35,
}

PROFILE_FACTORS = {
    "STANDARD": 1.0,
    "HEAVY_LUGGAGE": 1.4,
    "ASSISTED_MOBILITY": 1.8,
}

FOG_DELAY_SHIFT_MIN = 15.0


def classify_risk(probability: float) -> str:
    if probability >= RISK_THRESHOLDS["SAFE"]:
        return "SAFE"
    if probability >= RISK_THRESHOLDS["AT_RISK"]:
        return "AT_RISK"
    return "CRITICAL"


def calculate_connection_risk(
    scheduled_arrival_min: float,
    scheduled_departure_min: float,
    base_transfer_min: float,
    platform_change_min: float = 0,
    mobility_factor: float = 1.0,
    current_delay_min: float = 0,
    delay_uncertainty_min: float = 10,
    stale_minutes: float = 0,
    fog_index: float = 0,
    simulation_count: int = 2000,
    seed: int | None = 42,
) -> dict:
    values = [
        scheduled_arrival_min,
        scheduled_departure_min,
        base_transfer_min,
        platform_change_min,
        mobility_factor,
        current_delay_min,
        delay_uncertainty_min,
        stale_minutes,
        fog_index,
    ]

    if not all(math.isfinite(value) for value in values):
        raise ValueError("All numeric inputs must be finite.")

    if base_transfer_min < 0 or platform_change_min < 0:
        raise ValueError("Transfer times cannot be negative.")

    if mobility_factor <= 0:
        raise ValueError("Mobility factor must be positive.")

    if current_delay_min < 0:
        raise ValueError("Current delay cannot be negative.")

    if delay_uncertainty_min < 0 or stale_minutes < 0:
        raise ValueError("Uncertainty and staleness cannot be negative.")

    if not 0 <= fog_index <= 1:
        raise ValueError("fog_index must be between 0 and 1.")

    if simulation_count <= 0:
        raise ValueError("simulation_count must be positive.")

    transfer_time = (
        base_transfer_min * mobility_factor + platform_change_min
    )

    departure_deadline = scheduled_departure_min - transfer_time

    # Fog increases expected delay.
    fog_delay_shift = fog_index * FOG_DELAY_SHIFT_MIN

    mean_delay = current_delay_min + fog_delay_shift

    # Stale telemetry increases uncertainty.
    effective_uncertainty = delay_uncertainty_min * (
        1 + stale_minutes / 60
    )

    rng = random.Random(seed)

    simulated_arrivals = []

    for _ in range(simulation_count):
        simulated_delay = max(
            0.0,
            rng.gauss(mean_delay, effective_uncertainty),
        )

        simulated_arrivals.append(
            scheduled_arrival_min + simulated_delay
        )

    successful_connections = sum(
        arrival <= departure_deadline
        for arrival in simulated_arrivals
    )

    connection_probability = (
        successful_connections / simulation_count
    )

    sorted_arrivals = sorted(simulated_arrivals)

    def percentile(values: list[float], p: float) -> float:
        index = (len(values) - 1) * p
        lower = math.floor(index)
        upper = math.ceil(index)

        if lower == upper:
            return values[lower]

        fraction = index - lower

        return (
            values[lower] * (1 - fraction)
            + values[upper] * fraction
        )

    return {
        "connection_probability": round(connection_probability, 4),
        "risk_status": classify_risk(connection_probability),
        "p10_arrival_min": round(percentile(sorted_arrivals, 0.10), 2),
        "p50_arrival_min": round(percentile(sorted_arrivals, 0.50), 2),
        "p90_arrival_min": round(percentile(sorted_arrivals, 0.90), 2),
        "estimated_arrival_min": round(mean(simulated_arrivals), 2),
        "transfer_time_min": round(transfer_time, 2),
        "departure_deadline_min": round(departure_deadline, 2),
        "simulation_count": simulation_count,
        "assumptions": {
            "distribution": "Gaussian delay distribution",
            "base_uncertainty_min": delay_uncertainty_min,
            "fog_index": fog_index,
            "fog_delay_shift_min": round(fog_delay_shift, 2),
            "stale_minutes": stale_minutes,
            "effective_uncertainty_min": round(effective_uncertainty, 2),
            "early_arrivals_floored_at_zero": True,
            "seed": seed,
        },
    }
