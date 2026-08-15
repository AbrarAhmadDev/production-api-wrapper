import httpx
import respx


OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"


@respx.mock
def test_weather_endpoint(client):
    route = respx.get(OPEN_METEO_URL).mock(
        return_value=httpx.Response(
            200,
            json={
                "latitude": 1.3521,
                "longitude": 103.8198,
                "current": {
                    "temperature_2m": 30.0,
                },
                "hourly": {
                    "time": [
                        "2026-08-15T18:00",
                        "2026-08-15T19:00",
                    ],
                    "precipitation_probability": [
                        20,
                        40,
                    ],
                },
            },
        )
    )

    response = client.get(
        "/api/v1/weather",
        params={
            "latitude": 1.3521,
            "longitude": 103.8198,
        },
    )

    assert response.status_code == 200
    assert route.called


def test_invalid_latitude(client):
    response = client.get(
        "/api/v1/weather",
        params={
            "latitude": 100,
            "longitude": 103,
        },
    )

    assert response.status_code == 400


def test_invalid_longitude(client):
    response = client.get(
        "/api/v1/weather",
        params={
            "latitude": 1,
            "longitude": 181,
        },
    )

    assert response.status_code == 400


@respx.mock
def test_upstream_500_becomes_502(client):
    respx.get(OPEN_METEO_URL).mock(
        return_value=httpx.Response(500)
    )

    response = client.get(
        "/api/v1/weather",
        params={
            "latitude": 1,
            "longitude": 103,
        },
    )

    assert response.status_code == 502


@respx.mock
def test_upstream_503_becomes_502(client):
    respx.get(OPEN_METEO_URL).mock(
        return_value=httpx.Response(503)
    )

    response = client.get(
        "/api/v1/weather",
        params={
            "latitude": 1,
            "longitude": 103,
        },
    )

    assert response.status_code == 502


@respx.mock
def test_upstream_timeout_becomes_504(client):
    respx.get(OPEN_METEO_URL).mock(
        side_effect=httpx.ReadTimeout(
            "Open-Meteo request timed out"
        )
    )

    response = client.get(
        "/api/v1/weather",
        params={
            "latitude": 1,
            "longitude": 103,
        },
    )

    assert response.status_code == 504