
import json
from datetime import datetime
from pathlib import Path

from src.agent_recommender import recommend_backup_trains
from src.risk_engine import calculate_connection_risk
from src.storage import trip_storage


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
STATIONS_FILE = DATA_DIR / "stations_seed.json"


def load_railway_data():
    with STATIONS_FILE.open("r", encoding="utf-8-sig") as file:
        return json.load(file)


def get_station_config(junction_code):
    data = load_railway_data()

    for station in data["stations"]:
        if station["code"] == junction_code:
            return station

    return None


def tick_trip(event):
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

    try:
        body = json.loads(event.get("body") or "{}")

        required = [
            "current_delay_min",
            "delay_uncertainty_min",
            "fog_index",
            "stale_minutes",
        ]

        missing = [field for field in required if field not in body]

        if missing:
            return {
                "statusCode": 400,
                "body": json.dumps({
                    "error": "Missing telemetry fields",
                    "fields": missing,
                }),
            }

        station = get_station_config(trip["junction_code"])

        if not station:
            return {
                "statusCode": 400,
                "body": json.dumps({
                    "error": "Unknown junction_code",
                    "junction_code": trip["junction_code"],
                }),
            }

        scheduled_arrival = datetime.fromisoformat(
            trip["scheduled_arr_1"]
        )
        scheduled_departure = datetime.fromisoformat(
            trip["scheduled_dep_2"]
        )

        risk = calculate_connection_risk(
            scheduled_arrival_min=(
                scheduled_arrival.hour * 60 + scheduled_arrival.minute
            ),
            scheduled_departure_min=(
                scheduled_departure.hour * 60 + scheduled_departure.minute
            ),
            base_transfer_min=float(station["base_transfer_min"]),
            platform_change_min=5,
            mobility_factor=float(trip["mobility_factor"]),
            current_delay_min=float(body["current_delay_min"]),
            delay_uncertainty_min=float(body["delay_uncertainty_min"]),
            fog_index=float(body["fog_index"]),
            stale_minutes=float(body["stale_minutes"]),
        )

        ping = {
            "delay_min": float(body["current_delay_min"]),
            "remaining_km": float(body.get("remaining_km", 0)),
            "fog_index": float(body["fog_index"]),
            "stale_minutes": float(body["stale_minutes"]),
            "survival_prob": risk["connection_probability"],
            "p10_arrival_min": risk["p10_arrival_min"],
            "p90_arrival_min": risk["p90_arrival_min"],
            "risk_status": risk["risk_status"],
        }

        trip_storage.save_ping(trip_id, ping)

        trip_storage.update_current_state(
            trip_id,
            risk["risk_status"],
        )

        # Build backup recommendations from the synthetic station dataset.
        railway_data = load_railway_data()
        backup_ids = set(station.get("backup_trains", []))

        backup_trains = [
            train
            for train in railway_data["trains"]
            if train["train_id"] in backup_ids
        ]

        backup_recommendations = []
        recommendation_note = None

        if not backup_trains:
            recommendation_note = "No backup trains configured for this station."

        elif any(
            datetime.fromisoformat(train["scheduled_departure"]).date()
            != scheduled_arrival.date()
            for train in backup_trains
        ):
            recommendation_note = (
                "Backup train schedule date does not match the trip date. "
                "Recommendations are unavailable for this trip."
            )

        else:
            backup_recommendations = recommend_backup_trains(
                scheduled_arrival=trip["scheduled_arr_1"],
                transfer_time_min=risk["transfer_time_min"],
                backup_trains=backup_trains,
                current_delay_min=float(body["current_delay_min"]),
            )

        return {
            "statusCode": 200,
            "body": json.dumps({
                "trip_id": trip_id,
                "risk_analysis": risk,
                "telemetry": ping,
                "backup_recommendations": backup_recommendations,
                "recommendation_note": recommendation_note,
            }),
        }

    except (ValueError, TypeError, KeyError) as error:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": str(error)}),
        }
