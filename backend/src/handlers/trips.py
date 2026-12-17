import json
import uuid

from src.storage import trip_storage


def create_trip(event):
    try:
        body = json.loads(event.get("body") or "{}")

        required = [
            "user_email",
            "leg1_train",
            "leg2_train",
            "junction_code",
            "mobility_factor",
            "scheduled_arr_1",
            "scheduled_dep_2",
        ]

        missing = [field for field in required if field not in body]

        if missing:
            return {
                "statusCode": 400,
                "body": json.dumps({
                    "error": "Missing required fields",
                    "fields": missing,
                }),
            }

        trip = {
            "trip_id": str(uuid.uuid4()),
            "user_email": body["user_email"],
            "leg1_train": body["leg1_train"],
            "leg2_train": body["leg2_train"],
            "junction_code": body["junction_code"],
            "mobility_factor": float(body["mobility_factor"]),
            "scheduled_arr_1": body["scheduled_arr_1"],
            "scheduled_dep_2": body["scheduled_dep_2"],
            "current_state": "CREATED",
            "last_alert_state": "NONE",
        }

        created = trip_storage.create_trip(trip)

        return {
            "statusCode": 201,
            "body": json.dumps(created),
        }

    except ValueError as error:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": str(error)}),
        }


def get_trip(event):
    trip_id = event.get("pathParameters", {}).get("trip_id")

    if not trip_id:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "trip_id is required"}),
        }

    trip = trip_storage.get_trip(trip_id)

    if not trip:
        return {
            "statusCode": 404,
            "body": json.dumps({"error": "Trip not found"}),
        }

    return {
        "statusCode": 200,
        "body": json.dumps(trip),
    }
