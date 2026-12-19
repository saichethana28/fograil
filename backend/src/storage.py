
import os
import math
from datetime import datetime, timezone
from decimal import Decimal

from boto3.dynamodb.conditions import Attr, Key


def _to_dynamodb(value):
    """Convert Python values into DynamoDB-compatible values."""
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("DynamoDB cannot store NaN or infinity.")
        return Decimal(str(value))

    if isinstance(value, dict):
        return {
            key: _to_dynamodb(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [_to_dynamodb(item) for item in value]

    if isinstance(value, tuple):
        return [_to_dynamodb(item) for item in value]

    return value


def _from_dynamodb(value):
    """Convert DynamoDB Decimal values into JSON-compatible numbers."""
    if isinstance(value, Decimal):
        if value == value.to_integral_value():
            return int(value)
        return float(value)

    if isinstance(value, dict):
        return {
            key: _from_dynamodb(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [_from_dynamodb(item) for item in value]

    return value


class TripStorage:
    def __init__(self):
        self.table_name = os.environ.get("FOGRAIL_TABLE")
        self._local_trips = {}
        self._table = None

        if self.table_name:
            import boto3

            dynamodb = boto3.resource(
                "dynamodb",
                region_name=os.environ.get(
                    "AWS_REGION", "ap-southeast-2"
                ),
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
                Item=_to_dynamodb(item),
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
            item = response.get("Item")
            return _from_dynamodb(item) if item else None

        trip = self._local_trips.get(trip_id)
        return dict(trip) if trip else None

    def save_ping(self, trip_id: str, ping: dict):
        timestamp = datetime.now(timezone.utc).isoformat()

        if self._table:
            item = {
                "PK": f"TRIP#{trip_id}",
                "SK": f"PING#{timestamp}",
                **ping,
            }

            self._table.put_item(
                Item=_to_dynamodb(item)
            )
            return

        trip = self._local_trips.get(trip_id)

        if trip is not None:
            trip.setdefault("pings", []).append({
                "timestamp": timestamp,
                **ping,
            })

    def list_active_trips(self):
        if self._table:
            filter_expression = (
                Attr("SK").eq("META")
                & Attr("current_state").ne("COMPLETED")
            )

            response = self._table.scan(
                FilterExpression=filter_expression
            )

            trips = response.get("Items", [])

            while "LastEvaluatedKey" in response:
                response = self._table.scan(
                    FilterExpression=filter_expression,
                    ExclusiveStartKey=response["LastEvaluatedKey"],
                )
                trips.extend(response.get("Items", []))

            return _from_dynamodb(trips)

        return [
            dict(trip)
            for trip in self._local_trips.values()
            if trip.get("current_state") != "COMPLETED"
        ]

    def get_latest_ping(self, trip_id: str):
        if self._table:
            response = self._table.query(
                KeyConditionExpression=(
                    Key("PK").eq(f"TRIP#{trip_id}")
                    & Key("SK").begins_with("PING#")
                ),
                ScanIndexForward=False,
                Limit=1,
            )

            items = response.get("Items", [])
            return _from_dynamodb(items[0]) if items else None

        trip = self._local_trips.get(trip_id)

        if not trip:
            return None

        pings = trip.get("pings", [])
        return dict(pings[-1]) if pings else None


    def update_current_state(
        self, trip_id: str, new_state: str
    ) -> bool:
        """Update the latest calculated risk state without changing alert state."""
        if self._table:
            from botocore.exceptions import ClientError

            try:
                self._table.update_item(
                    Key={
                        "PK": f"TRIP#{trip_id}",
                        "SK": "META",
                    },
                    UpdateExpression="SET current_state = :new_state",
                    ConditionExpression="attribute_exists(PK)",
                    ExpressionAttributeValues={
                        ":new_state": new_state,
                    },
                )
                return True

            except ClientError as error:
                if (
                    error.response.get("Error", {}).get("Code")
                    == "ConditionalCheckFailedException"
                ):
                    return False
                raise

        trip = self._local_trips.get(trip_id)

        if not trip:
            return False

        trip["current_state"] = new_state
        return True


    def update_alert_state_if_changed(
        self, trip_id: str, new_state: str
    ) -> bool:
        if self._table:
            from botocore.exceptions import ClientError

            try:
                self._table.update_item(
                    Key={
                        "PK": f"TRIP#{trip_id}",
                        "SK": "META",
                    },
                    UpdateExpression=(
                        "SET last_alert_state = :new_state, "
                        "current_state = :new_state"
                    ),
                    ConditionExpression=(
                        "attribute_not_exists(last_alert_state) "
                        "OR last_alert_state <> :new_state"
                    ),
                    ExpressionAttributeValues={
                        ":new_state": new_state,
                    },
                )
                return True

            except ClientError as error:
                if (
                    error.response.get("Error", {}).get("Code")
                    == "ConditionalCheckFailedException"
                ):
                    return False
                raise

        trip = self._local_trips.get(trip_id)

        if not trip:
            return False

        if trip.get("last_alert_state") == new_state:
            return False

        trip["last_alert_state"] = new_state
        trip["current_state"] = new_state
        return True


trip_storage = TripStorage()
