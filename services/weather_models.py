from pydantic import BaseModel


class CurrentWeather(BaseModel):
    temperature: float


class HourlyForecast(BaseModel):
    time: str
    precipitation_probability: int


class HourlyWeather(BaseModel):
    forecasts: list[HourlyForecast]

class WeatherData(BaseModel):
    latitude: float
    longitude: float
    current: CurrentWeather
    hourly: HourlyWeather