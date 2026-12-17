import json

from src.handlers.trips import create_trip, get_trip
from src.storage import trip_storage


def test_create_and_retrieve_trip():
    event = {
        "body": json.dumps({
            "user_email": "demo@example.com",
            "leg1_train": "FR101",
            "leg2_train": "FR202",
            "junction_code": "CNB",
            "mobility_factor": 1.0,
            "scheduled_arr_1": "2026-12-18T10:00:00+05:30",
            "scheduled_dep_2": "2026-12-18T10:45:00+05:30",
        })
    }

    created = create_trip(event)

    assert created["statusCode"] == 201

    trip = json.loads(created["body"])

    retrieved = get_trip({
        "pathParameters": {"trip_id": trip["trip_id"]}
    })

    assert retrieved["statusCode"] == 200
    assert json.loads(retrieved["body"])["trip_id"] == trip["trip_id"]


def test_create_trip_rejects_missing_fields():
    response = create_trip({"body": "{}"})

    assert response["statusCode"] == 400


def test_get_trip_returns_404_for_unknown_id():
    response = get_trip({
        "pathParameters": {"trip_id": "UNKNOWN-TRIP"}
    })

    assert response["statusCode"] == 404
