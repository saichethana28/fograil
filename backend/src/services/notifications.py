
import json
import os


def send_risk_alert(trip: dict, ping: dict) -> dict:
    """Publish an alert for the configured FogRail demo recipient."""

    topic_arn = os.environ.get("ALERTS_TOPIC_ARN")
    configured_email = os.environ.get("ALERTS_EMAIL")

    if not topic_arn:
        return {
            "sent": False,
            "reason": "SNS topic is not configured",
        }

    if not configured_email:
        return {
            "sent": False,
            "reason": "SNS alert email is not configured",
        }

    trip_email = (trip.get("user_email") or "").strip().lower()

    if trip_email != configured_email.strip().lower():
        return {
            "sent": False,
            "reason": "Trip email does not match configured recipient",
        }

    risk_status = ping.get("risk_status", "UNKNOWN")
    probability = float(ping.get("survival_prob", 0))

    message = {
        "project": "FogRail",
        "trip_id": trip.get("trip_id"),
        "incoming_train": trip.get("leg1_train"),
        "connecting_train": trip.get("leg2_train"),
        "junction": trip.get("junction_code"),
        "risk_status": risk_status,
        "connection_probability": round(probability, 4),
        "message": (
            "Your connecting train may be at risk. "
            "Please review the latest FogRail connection analysis."
        ),
        "data_source": "Latest available telemetry",
    }

    import boto3

    sns = boto3.client(
        "sns",
        region_name=os.environ.get(
            "AWS_REGION", "ap-southeast-2"
        ),
    )

    response = sns.publish(
        TopicArn=topic_arn,
        Subject=f"FogRail connection alert: {risk_status}",
        Message=json.dumps(message, indent=2),
    )

    return {
        "sent": True,
        "message_id": response.get("MessageId"),
    }
