
from src.services.notifications import send_risk_alert


def test_notification_skipped_without_topic(monkeypatch):
    monkeypatch.delenv("ALERTS_TOPIC_ARN", raising=False)
    monkeypatch.setenv("ALERTS_EMAIL", "demo@example.com")

    result = send_risk_alert(
        {"user_email": "demo@example.com"},
        {"risk_status": "AT_RISK", "survival_prob": 0.5},
    )

    assert result["sent"] is False
    assert result["reason"] == "SNS topic is not configured"


def test_notification_skipped_without_configured_email(monkeypatch):
    monkeypatch.setenv("ALERTS_TOPIC_ARN", "arn:example:topic")
    monkeypatch.delenv("ALERTS_EMAIL", raising=False)

    result = send_risk_alert(
        {"user_email": "demo@example.com"},
        {"risk_status": "AT_RISK", "survival_prob": 0.5},
    )

    assert result["sent"] is False
    assert result["reason"] == "SNS alert email is not configured"


def test_notification_rejects_different_recipient(monkeypatch):
    monkeypatch.setenv("ALERTS_TOPIC_ARN", "arn:example:topic")
    monkeypatch.setenv("ALERTS_EMAIL", "demo@example.com")

    result = send_risk_alert(
        {"user_email": "other@example.com"},
        {"risk_status": "AT_RISK", "survival_prob": 0.5},
    )

    assert result["sent"] is False
    assert result["reason"] == (
        "Trip email does not match configured recipient"
    )
