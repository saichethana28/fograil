from src.app import run_demo


def test_complete_demo_journey():
    result = run_demo()

    assert result["trip_id"] == "FOGRAIL-DEMO-001"

    assert result["journey"] == {
        "source": "New Delhi",
        "transfer": "Kanpur Central",
        "destination": "Varanasi Junction",
    }

    assert result["risk_analysis"]["simulation_count"] == 2000

    assert result["backup_recommendations"][0]["train_id"] == "FR203"

    assert result["backup_recommendations"][0]["feasible"] is True

    assert result["data_source"] == "Synthetic demonstration data"
