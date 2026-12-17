import json

from src.app import lambda_handler


def test_complete_api_flow():
    # 1. Create a trip
    create_response = lambda_handler({
        "routeKey": "POST /trips",
        "requestContext": {"http": {"method": "POST"}},
        "body": json.dumps({
            "user_email": "demo@example.com",
            "leg1_train": "FR101",
            "leg2_train": "FR202",
            "junction_code": "CNB",
            "mobility_factor": 1.0,
            "scheduled_arr_1": "2026-12-18T10:00:00+05:30",
            "scheduled_dep_2": "2026-12-18T10:45:00+05:30",
        }),
        "pathParameters": None,
    }, None)

    assert create_response["statusCode"] == 201

    created_trip = json.loads(create_response["body"])
    trip_id = created_trip["trip_id"]

    # 2. Retrieve the created trip
    get_response = lambda_handler({
        "routeKey": "GET /trips/{trip_id}",
        "requestContext": {"http": {"method": "GET"}},
        "pathParameters": {"trip_id": trip_id},
    }, None)

    assert get_response["statusCode"] == 200
    assert json.loads(get_response["body"])["trip_id"] == trip_id

    # 3. Submit telemetry through the tick endpoint
    tick_response = lambda_handler({
        "routeKey": "POST /trips/{trip_id}/tick",
        "requestContext": {"http": {"method": "POST"}},
        "pathParameters": {"trip_id": trip_id},
        "body": json.dumps({
            "current_delay_min": 5,
            "delay_uncertainty_min": 10,
            "fog_index": 0.7,
            "stale_minutes": 15,
            "remaining_km": 40,
        }),
    }, None)

    assert tick_response["statusCode"] == 200

    tick_result = json.loads(tick_response["body"])

    assert tick_result["trip_id"] == trip_id
    assert "risk_analysis" in tick_result
    assert "telemetry" in tick_result
    assert tick_result["telemetry"]["risk_status"] in {
        "SAFE", "AT_RISK", "CRITICAL"
    }

    # 4. Verify CORS headers
    assert (
        tick_response["headers"]["Access-Control-Allow-Origin"] == "*"
    )
