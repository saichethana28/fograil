import json

from src.handlers.trips import create_trip
from src.handlers.tick import tick_trip
from src.storage import trip_storage


def create_test_trip():
    created = create_trip({
        "body": json.dumps({
            "user_email": "demo@example.com",
            "leg1_train": "FR101",
            "leg2_train": "FR202",
            "junction_code": "CNB",
            "mobility_factor": 1.0,
            "scheduled_arr_1": "2026-12-20T10:00:00+05:30",
            "scheduled_dep_2": "2026-12-20T10:45:00+05:30",
        })
    })
    return json.loads(created["body"])["trip_id"]


def test_tick_calculates_and_stores_risk():
    trip_id = create_test_trip()

    response = tick_trip({
        "pathParameters": {"trip_id": trip_id},
        "body": json.dumps({
            "current_delay_min": 5,
            "delay_uncertainty_min": 10,
            "fog_index": 0.7,
            "stale_minutes": 15,
            "remaining_km": 40,
        }),
    })

    assert response["statusCode"] == 200

    result = json.loads(response["body"])

    assert "risk_analysis" in result
    assert result["risk_analysis"]["transfer_time_min"] == 20.0
    assert result["risk_analysis"]["assumptions"]["fog_index"] == 0.7
    assert result["telemetry"]["risk_status"] in {
        "SAFE", "AT_RISK", "CRITICAL"
    }
    stored_trip = trip_storage.get_trip(trip_id)

    assert stored_trip["current_state"] == (
        result["risk_analysis"]["risk_status"]
    )


def test_tick_returns_404_for_unknown_trip():
    response = tick_trip({
        "pathParameters": {"trip_id": "UNKNOWN"},
        "body": "{}",
    })

    assert response["statusCode"] == 404


def test_tick_rejects_missing_telemetry():
    trip_id = create_test_trip()

    response = tick_trip({
        "pathParameters": {"trip_id": trip_id},
        "body": "{}",
    })

    assert response["statusCode"] == 400


def test_tick_returns_backup_recommendations_for_matching_date():
    trip_id = create_test_trip()

    response = tick_trip({
        "pathParameters": {"trip_id": trip_id},
        "body": json.dumps({
            "current_delay_min": 70,
            "delay_uncertainty_min": 10,
            "fog_index": 0.7,
            "stale_minutes": 5,
            "remaining_km": 80,
        }),
    })

    assert response["statusCode"] == 200

    result = json.loads(response["body"])
    recommendations = result["backup_recommendations"]

    assert len(recommendations) == 1
    assert recommendations[0]["train_id"] == "FR203"
    assert recommendations[0]["feasible"] is True
    assert recommendations[0]["transfer_buffer_min"] == 30.0
    assert recommendations[0]["rank"] == 1
    assert result["recommendation_note"] is None
