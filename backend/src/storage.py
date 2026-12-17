import os
from datetime import datetime, timezone


class TripStorage:
    def __init__(self):
        self.table_name = os.environ.get("FOGRAIL_TABLE")
        self._local_trips = {}

        self._table = None

        if self.table_name:
            import boto3

            dynamodb = boto3.resource(
                "dynamodb",
                region_name=os.environ.get("AWS_REGION", "ap-southeast-2"),
            )
            self._table = dynamodb.Table(self.table_name)

    def create_trip(self, trip: dict) -> dict:
        trip_id = trip["trip_id"]

        if self._table:
            item = {
                "PK": f"TRIP#{trip_id}",
                "SK": "META",
                **trip,
            }

            self._table.put_item(
                Item=item,
                ConditionExpression="attribute_not_exists(PK)",
            )
            return item

        if trip_id in self._local_trips:
            raise ValueError("Trip already exists.")

        self._local_trips[trip_id] = dict(trip)
        return dict(trip)

    def get_trip(self, trip_id: str):
        if self._table:
            response = self._table.get_item(
                Key={
                    "PK": f"TRIP#{trip_id}",
                    "SK": "META",
                }
            )
            return response.get("Item")

        trip = self._local_trips.get(trip_id)
        return dict(trip) if trip else None

    def save_ping(self, trip_id: str, ping: dict):
        timestamp = datetime.now(timezone.utc).isoformat()

        if self._table:
            self._table.put_item(
                Item={
                    "PK": f"TRIP#{trip_id}",
                    "SK": f"PING#{timestamp}",
                    **ping,
                }
            )
            return

        trip = self._local_trips.get(trip_id)

        if trip is not None:
            trip.setdefault("pings", []).append({
                "timestamp": timestamp,
                **ping,
            })


trip_storage = TripStorage()
