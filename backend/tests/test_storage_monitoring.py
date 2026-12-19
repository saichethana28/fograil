
from src.storage import TripStorage


def make_storage():
    storage = TripStorage()
    storage._local_trips = {}
    return storage


def make_trip(trip_id="trip-001", state="CREATED"):
    return {
        "trip_id": trip_id,
        "user_email": "demo@example.com",
        "current_state": state,
        "last_alert_state": "NONE",
    }


def test_list_active_trips_excludes_completed():
    storage = make_storage()

    storage.create_trip(make_trip("trip-001", "CREATED"))
    storage.create_trip(make_trip("trip-002", "COMPLETED"))

    trips = storage.list_active_trips()

    assert len(trips) == 1
    assert trips[0]["trip_id"] == "trip-001"


def test_get_latest_ping_returns_latest_saved_ping():
    storage = make_storage()
    storage.create_trip(make_trip())

    storage.save_ping("trip-001", {"risk_status": "SAFE"})
    storage.save_ping("trip-001", {"risk_status": "AT_RISK"})

    latest = storage.get_latest_ping("trip-001")

    assert latest["risk_status"] == "AT_RISK"


def test_get_latest_ping_returns_none_without_pings():
    storage = make_storage()
    storage.create_trip(make_trip())

    assert storage.get_latest_ping("trip-001") is None


def test_alert_state_updates_when_state_changes():
    storage = make_storage()
    storage.create_trip(make_trip())

    changed = storage.update_alert_state_if_changed(
        "trip-001", "AT_RISK"
    )

    trip = storage.get_trip("trip-001")

    assert changed is True
    assert trip["last_alert_state"] == "AT_RISK"
    assert trip["current_state"] == "AT_RISK"


def test_duplicate_alert_state_is_ignored():
    storage = make_storage()
    storage.create_trip(make_trip())

    storage.update_alert_state_if_changed("trip-001", "AT_RISK")

    changed = storage.update_alert_state_if_changed(
        "trip-001", "AT_RISK"
    )

    assert changed is False


def test_unknown_trip_does_not_update_alert_state():
    storage = make_storage()

    changed = storage.update_alert_state_if_changed(
        "unknown-trip", "CRITICAL"
    )

    assert changed is False



def test_current_state_updates_without_changing_alert_state():
    storage = make_storage()
    storage.create_trip(make_trip())

    changed = storage.update_current_state(
        "trip-001", "CRITICAL"
    )

    trip = storage.get_trip("trip-001")

    assert changed is True
    assert trip["current_state"] == "CRITICAL"
    assert trip["last_alert_state"] == "NONE"


def test_current_state_can_change_multiple_times():
    storage = make_storage()
    storage.create_trip(make_trip())

    storage.update_current_state("trip-001", "SAFE")
    storage.update_current_state("trip-001", "AT_RISK")
    storage.update_current_state("trip-001", "CRITICAL")

    trip = storage.get_trip("trip-001")

    assert trip["current_state"] == "CRITICAL"
    assert trip["last_alert_state"] == "NONE"


def test_unknown_trip_does_not_update_current_state():
    storage = make_storage()

    changed = storage.update_current_state(
        "unknown-trip", "CRITICAL"
    )

    assert changed is False
