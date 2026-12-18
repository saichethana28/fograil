
from src.storage import trip_storage
from src.services.notifications import send_risk_alert


def lambda_handler(event, context):
    """Process latest telemetry and publish risk-state notifications."""

    results = {
        "processed": 0,
        "skipped_no_telemetry": 0,
        "state_changes": 0,
        "alerts_sent": 0,
        "errors": [],
    }

    trips = trip_storage.list_active_trips()

    for trip in trips:
        trip_id = trip.get("trip_id")

        try:
            ping = trip_storage.get_latest_ping(trip_id)

            if not ping:
                results["skipped_no_telemetry"] += 1
                continue

            risk_status = ping.get("risk_status")

            if risk_status not in ("SAFE", "AT_RISK", "CRITICAL"):
                results["errors"].append({
                    "trip_id": trip_id,
                    "error": "Invalid or missing risk status",
                })
                continue

            results["processed"] += 1

            if trip.get("last_alert_state") == risk_status:
                continue

            # SAFE is recorded as a state transition, but does not
            # generate a warning email.
            if risk_status == "SAFE":
                changed = trip_storage.update_alert_state_if_changed(
                    trip_id,
                    risk_status,
                )

                if changed:
                    results["state_changes"] += 1

                continue

            # For AT_RISK and CRITICAL, publish before recording
            # the state so failed notifications can be retried.
            notification = send_risk_alert(trip, ping)

            if not notification.get("sent"):
                results["errors"].append({
                    "trip_id": trip_id,
                    "error": notification.get(
                        "reason", "Notification was not sent"
                    ),
                })
                continue

            changed = trip_storage.update_alert_state_if_changed(
                trip_id,
                risk_status,
            )

            if changed:
                results["state_changes"] += 1
                results["alerts_sent"] += 1

        except Exception as error:
            results["errors"].append({
                "trip_id": trip_id,
                "error": str(error),
            })

    return {
        "statusCode": 200,
        "body": results,
    }
