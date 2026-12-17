from src.handlers.stations import get_stations


def test_get_stations_returns_all_stations():
    stations = get_stations()

    assert len(stations) == 3

    codes = {station["code"] for station in stations}

    assert codes == {"NDLS", "CNB", "BSB"}
