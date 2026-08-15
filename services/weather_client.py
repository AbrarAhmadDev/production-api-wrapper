import httpx
from pydantic import ValidationError
from core.config import OPEN_METEO_BASE_URL, UPSTREAM_TIMEOUT

from services.weather_models import (
    CurrentWeather,
    HourlyWeather,
    WeatherData,
    HourlyForecast
)


class WeatherClientError(Exception):
    """Base exception for weather client failures."""


class InvalidCoordinatesError(WeatherClientError):
    """Raised when latitude or longitude is outside valid bounds."""


class WeatherUpstreamError(WeatherClientError):
    """Raised when the upstream weather provider fails."""


class WeatherUpstreamTimeoutError(WeatherClientError):
    """Raised when the upstream weather provider times out."""


def validate_coordinates(latitude: float, longitude: float) -> None:
    if not -90 <= latitude <= 90:
        raise InvalidCoordinatesError(
            "Latitude must be between -90 and 90."
        )

    if not -180 <= longitude <= 180:
        raise InvalidCoordinatesError(
            "Longitude must be between -180 and 180."
        )


async def get_weather(latitude: float, longitude: float):
    validate_coordinates(latitude, longitude)

    try:
        async with httpx.AsyncClient(
            timeout=UPSTREAM_TIMEOUT
        ) as client:
            response = await client.get(
                OPEN_METEO_BASE_URL,
                params={
                    "latitude": latitude,
                    "longitude": longitude,
                    "current": "temperature_2m",
                    "hourly": "temperature_2m,precipitation_probability",
                    "timezone": "auto",
                    "forecast_days": 2,
                },
            )

    except httpx.TimeoutException as exc:
        raise WeatherUpstreamTimeoutError(
            "The weather provider did not respond within 5 seconds."
        ) from exc

    except httpx.HTTPError as exc:
        raise WeatherUpstreamError(
            "Unable to communicate with the weather provider."
        ) from exc

    if response.status_code in (500, 503):
        raise WeatherUpstreamError(
            "The weather provider returned an upstream server error."
        )

    data = response.json()

    try:
        hourly_times = data["hourly"]["time"]

        precipitation_probabilities = data["hourly"][
            "precipitation_probability"
        ]

        forecasts = [
            HourlyForecast(
                time=time,
                precipitation_probability=probability,
            )
            for time, probability in zip(
                hourly_times,
                precipitation_probabilities,
            )
        ]

        return WeatherData(
            latitude=data["latitude"],
            longitude=data["longitude"],
            current=CurrentWeather(
                temperature=data["current"]["temperature_2m"],
            ),
            hourly=HourlyWeather(
                forecasts=forecasts,
            ),
        )

    except (KeyError, TypeError, ValidationError) as exc:
        raise WeatherUpstreamError(
            "The weather provider returned an invalid response."
        ) from exc