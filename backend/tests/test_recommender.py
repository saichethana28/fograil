from src.agent_recommender import recommend_backup_trains


def test_recommender_ranks_feasible_train_first():
    trains = [
        {
            "train_id": "FR203",
            "name": "Backup Express",
            "destination": "BSB",
            "scheduled_departure": "2026-12-18T12:00:00+05:30",
        },
        {
            "train_id": "FR204",
            "name": "Earlier Express",
            "destination": "BSB",
            "scheduled_departure": "2026-12-18T10:10:00+05:30",
        },
    ]

    results = recommend_backup_trains(
        scheduled_arrival="2026-12-18T10:00:00+05:30",
        transfer_time_min=20,
        backup_trains=trains,
    )

    assert results[0]["train_id"] == "FR203"
    assert results[0]["feasible"] is True
    assert results[1]["feasible"] is False


def test_recommender_calculates_transfer_buffer():
    trains = [
        {
            "train_id": "FR203",
            "name": "Backup Express",
            "destination": "BSB",
            "scheduled_departure": "2026-12-18T12:00:00+05:30",
        }
    ]

    results = recommend_backup_trains(
        scheduled_arrival="2026-12-18T10:00:00+05:30",
        transfer_time_min=20,
        backup_trains=trains,
        current_delay_min=10,
    )

    assert results[0]["transfer_buffer_min"] == 90


def test_empty_backup_list():
    results = recommend_backup_trains(
        scheduled_arrival="2026-12-18T10:00:00+05:30",
        transfer_time_min=20,
        backup_trains=[],
    )

    assert results == []
