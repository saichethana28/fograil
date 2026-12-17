import json

from src.app import lambda_handler


def test_get_stations_route():
    response = lambda_handler({
        "routeKey": "GET /stations",
        "requestContext": {
            "http": {"method": "GET"}
        },
    }, None)

    assert response["statusCode"] == 200
    assert "Access-Control-Allow-Origin" in response["headers"]
    assert isinstance(json.loads(response["body"]), list)


def test_unknown_route_returns_404():
    response = lambda_handler({
        "routeKey": "GET /unknown",
        "requestContext": {
            "http": {"method": "GET"}
        },
    }, None)

    assert response["statusCode"] == 404


def test_options_returns_cors_headers():
    response = lambda_handler({
        "routeKey": "OPTIONS /trips",
        "requestContext": {
            "http": {"method": "OPTIONS"}
        },
    }, None)

    assert response["statusCode"] == 204
    assert response["headers"]["Access-Control-Allow-Origin"] == "*"
