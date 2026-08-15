import httpx
import respx


OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"


def mock_weather_response():
    return httpx.Response(
        200,
        json={
            "latitude": 1.0,
            "longitude": 103.0,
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


@respx.mock
def test_weather_rate_limit(client):
    respx.get(
        OPEN_METEO_URL
    ).mock(
        return_value=mock_weather_response()
    )

    for _ in range(5):
        response = client.get(
            "/api/v1/weather",
            params={
                "latitude": 1,
                "longitude": 103,
            },
        )

        assert response.status_code == 200

    response = client.get(
        "/api/v1/weather",
        params={
            "latitude": 1,
            "longitude": 103,
        },
    )

    assert response.status_code == 429