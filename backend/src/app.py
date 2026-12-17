import json
from pathlib import Path

from src.agent_recommender import recommend_backup_trains
from src.risk_engine import calculate_connection_risk


DATA_DIR = Path(__file__).parent / "data"


def load_demo_data():
    with (DATA_DIR / "stations_seed.json").open(
        "r", encoding="utf-8-sig"
    ) as file:
        railway_data = json.load(file)

    with (DATA_DIR / "demo_trip.json").open(
        "r", encoding="utf-8-sig"
    ) as file:
        demo_trip = json.load(file)

    return railway_data, demo_trip


def run_demo():
    railway_data, trip = load_demo_data()

    stations = {
        station["code"]: station
        for station in railway_data["stations"]
    }

    trains = {
        train["train_id"]: train
        for train in railway_data["trains"]
    }

    incoming_train = trains[trip["incoming_train_id"]]
    connecting_train = trains[trip["connecting_train_id"]]
    transfer_station = stations[trip["transfer_station"]]

    # Convert the scheduled arrival and departure to minutes
    # from midnight in the same local timezone.
    from datetime import datetime

    scheduled_arrival = datetime.fromisoformat(
        incoming_train["scheduled_arrival"]
    )
    scheduled_departure = datetime.fromisoformat(
        connecting_train["scheduled_departure"]
    )

    arrival_min = scheduled_arrival.hour * 60 + scheduled_arrival.minute
    departure_min = scheduled_departure.hour * 60 + scheduled_departure.minute

    risk = calculate_connection_risk(
        scheduled_arrival_min=arrival_min,
        scheduled_departure_min=departure_min,
        base_transfer_min=transfer_station["base_transfer_min"],
        platform_change_min=trip["platform_change_min"],
        mobility_factor=trip["mobility_factor"],
        current_delay_min=5,
        delay_uncertainty_min=10,
        stale_minutes=15,
        fog_index=transfer_station["fog_severity"],
    )

    backup_trains = [
        train
        for train in railway_data["trains"]
        if train["train_id"] in transfer_station["backup_trains"]
    ]

    recommendations = recommend_backup_trains(
        scheduled_arrival=incoming_train["scheduled_arrival"],
        transfer_time_min=risk["transfer_time_min"],
        backup_trains=backup_trains,
        current_delay_min=5,
    )

    return {
        "trip_id": trip["trip_id"],
        "journey": {
            "source": stations[trip["source_station"]]["name"],
            "transfer": transfer_station["name"],
            "destination": stations[trip["destination_station"]]["name"],
        },
        "incoming_train": incoming_train["name"],
        "connecting_train": connecting_train["name"],
        "risk_analysis": risk,
        "backup_recommendations": recommendations,
        "data_source": "Synthetic demonstration data",
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
