
from src.handlers import monitor


class FakeStorage:
    def __init__(self, trips, pings):
        self.trips = trips
        self.pings = pings
        self.states = {}

    def list_active_trips(self):
        return [
            {
                **trip,
                "last_alert_state": self.states.get(
                    trip["trip_id"],
                    trip.get("last_alert_state"),
                ),
            }
            for trip in self.trips
        ]

    def get_latest_ping(self, trip_id):
        return self.pings.get(trip_id)

    def update_alert_state_if_changed(self, trip_id, new_state):
        if self.states.get(trip_id) == new_state:
            return False

        self.states[trip_id] = new_state
        return True


def test_monitor_skips_trip_without_telemetry(monkeypatch):
    storage = FakeStorage(
        trips=[{"trip_id": "trip-1"}],
        pings={},
    )

    monkeypatch.setattr(monitor, "trip_storage", storage)

    result = monitor.lambda_handler({}, None)

    assert result["body"]["skipped_no_telemetry"] == 1
    assert result["body"]["processed"] == 0


def test_monitor_detects_new_risk_state(monkeypatch):
    storage = FakeStorage(
        trips=[{"trip_id": "trip-1"}],
        pings={
            "trip-1": {
                "risk_status": "AT_RISK",
                "survival_prob": 0.5,
            }
        },
    )

    sent = []

    monkeypatch.setattr(monitor, "trip_storage", storage)
    monkeypatch.setattr(
        monitor,
        "send_risk_alert",
        lambda trip, ping: sent.append(trip["trip_id"])
        or {"sent": True},
    )

    result = monitor.lambda_handler({}, None)

    assert result["body"]["state_changes"] == 1
    assert result["body"]["alerts_sent"] == 1
    assert sent == ["trip-1"]


def test_monitor_does_not_repeat_same_state(monkeypatch):
    storage = FakeStorage(
        trips=[{"trip_id": "trip-1"}],
        pings={
            "trip-1": {
                "risk_status": "CRITICAL",
                "survival_prob": 0.2,
            }
        },
    )

    storage.states["trip-1"] = "CRITICAL"
    sent = []

    monkeypatch.setattr(monitor, "trip_storage", storage)
    monkeypatch.setattr(
        monitor,
        "send_risk_alert",
        lambda trip, ping: sent.append(trip["trip_id"])
        or {"sent": True},
    )

    result = monitor.lambda_handler({}, None)

    assert result["body"]["state_changes"] == 0
    assert result["body"]["alerts_sent"] == 0
    assert sent == []


def test_monitor_rejects_invalid_risk_status(monkeypatch):
    storage = FakeStorage(
        trips=[{"trip_id": "trip-1"}],
        pings={
            "trip-1": {
                "risk_status": "UNKNOWN",
                "survival_prob": 0.2,
            }
        },
    )

    monkeypatch.setattr(monitor, "trip_storage", storage)

    result = monitor.lambda_handler({}, None)

    assert len(result["body"]["errors"]) == 1
    assert result["body"]["state_changes"] == 0


def test_monitor_does_not_update_state_when_notification_fails(
    monkeypatch,
):
    storage = FakeStorage(
        trips=[{"trip_id": "trip-1"}],
        pings={
            "trip-1": {
                "risk_status": "CRITICAL",
                "survival_prob": 0.2,
            }
        },
    )

    monkeypatch.setattr(monitor, "trip_storage", storage)
    monkeypatch.setattr(
        monitor,
        "send_risk_alert",
        lambda trip, ping: {
            "sent": False,
            "reason": "SNS unavailable",
        },
    )

    result = monitor.lambda_handler({}, None)

    assert result["body"]["alerts_sent"] == 0
    assert result["body"]["state_changes"] == 0
    assert "trip-1" not in storage.states


def test_monitor_retries_notification_on_next_invocation(
    monkeypatch,
):
    storage = FakeStorage(
        trips=[{"trip_id": "trip-1"}],
        pings={
            "trip-1": {
                "risk_status": "AT_RISK",
                "survival_prob": 0.5,
            }
        },
    )

    attempts = {"count": 0}

    def fake_notification(trip, ping):
        attempts["count"] += 1

        if attempts["count"] == 1:
            return {"sent": False, "reason": "Temporary failure"}

        return {"sent": True}

    monkeypatch.setattr(monitor, "trip_storage", storage)
    monkeypatch.setattr(
        monitor, "send_risk_alert", fake_notification
    )

    first = monitor.lambda_handler({}, None)
    second = monitor.lambda_handler({}, None)

    assert first["body"]["alerts_sent"] == 0
    assert second["body"]["alerts_sent"] == 1
    assert attempts["count"] == 2


def test_monitor_records_safe_state_without_sending_email(monkeypatch):
    storage = FakeStorage(
        trips=[{"trip_id": "trip-1"}],
        pings={
            "trip-1": {
                "risk_status": "SAFE",
                "survival_prob": 0.85,
            }
        },
    )

    sent = []

    monkeypatch.setattr(monitor, "trip_storage", storage)
    monkeypatch.setattr(
        monitor,
        "send_risk_alert",
        lambda trip, ping: sent.append(trip["trip_id"])
        or {"sent": True},
    )

    result = monitor.lambda_handler({}, None)

    assert result["body"]["state_changes"] == 1
    assert result["body"]["alerts_sent"] == 0
    assert storage.states["trip-1"] == "SAFE"
    assert sent == []
