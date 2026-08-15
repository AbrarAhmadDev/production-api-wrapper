from services.webhook_engine import (
    is_extreme_temperature,
    has_upcoming_rain,
)
from services.weather_models import HourlyForecast


def test_extreme_temperature_hot():
    assert is_extreme_temperature(35) is True
    assert is_extreme_temperature(36) is True


def test_extreme_temperature_freezing():
    assert is_extreme_temperature(0) is True
    assert is_extreme_temperature(-1) is True


def test_normal_temperature():
    assert is_extreme_temperature(20) is False


def test_upcoming_rain_boundary():
    forecasts = [
        HourlyForecast(
            time="2026-08-15T18:00",
            precipitation_probability=50,
        )
    ]

    assert has_upcoming_rain(forecasts) is False


def test_upcoming_rain_trigger():
    forecasts = [
        HourlyForecast(
            time="2026-08-15T18:00",
            precipitation_probability=51,
        )
    ]

    assert has_upcoming_rain(forecasts) is True