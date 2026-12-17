import json
from pathlib import Path


DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "stations_seed.json"


def get_stations():
    with DATA_FILE.open("r", encoding="utf-8-sig") as file:
        data = json.load(file)

    return data["stations"]
