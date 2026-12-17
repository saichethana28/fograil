from datetime import datetime
from typing import Any


def _parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value)


def recommend_backup_trains(
    scheduled_arrival: str,
    transfer_time_min: float,
    backup_trains: list[dict[str, Any]],
    current_delay_min: float = 0,
) -> list[dict[str, Any]]:
    """
    Rank backup trains by:
    1. Whether the passenger can feasibly transfer.
    2. Available transfer buffer.
    3. Estimated arrival time at destination.
    """

    if transfer_time_min < 0 or current_delay_min < 0:
        raise ValueError("Transfer time and delay cannot be negative.")

    arrival = _parse_time(scheduled_arrival)

    if not backup_trains:
        return []

    recommendations = []

    for train in backup_trains:
        departure = _parse_time(train["scheduled_departure"])

        if departure.tzinfo != arrival.tzinfo:
            raise ValueError("Train times must use compatible timezones.")

        estimated_arrival = arrival.timestamp() + (
            current_delay_min * 60
        )

        earliest_departure = (
            estimated_arrival + transfer_time_min * 60
        )

        buffer_min = (
            departure.timestamp() - earliest_departure
        ) / 60

        feasible = buffer_min >= 0

        recommendations.append({
            "train_id": train["train_id"],
            "train_name": train["name"],
            "scheduled_departure": train["scheduled_departure"],
            "transfer_buffer_min": round(buffer_min, 2),
            "feasible": feasible,
            "destination": train["destination"],
        })

    recommendations.sort(
        key=lambda item: (
            not item["feasible"],
            -item["transfer_buffer_min"] if item["feasible"]
            else abs(item["transfer_buffer_min"]),
            item["scheduled_departure"],
        )
    )

    for rank, recommendation in enumerate(recommendations, start=1):
        recommendation["rank"] = rank

    return recommendations
