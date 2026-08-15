from uuid import uuid4
import httpx
from services.weather_models import HourlyForecast
from services.weather_models import WeatherData
from services.webhook_models import (
    WebhookCondition,
    WebhookSubscription,
    WebhookSubscriptionCreate,
    WebhookTrigger,
)


subscriptions: dict[str, WebhookSubscription] = {}


def create_subscription(
    data: WebhookSubscriptionCreate,
) -> WebhookSubscription:

    subscription = WebhookSubscription(
        id=str(uuid4()),
        destination_url=data.destination_url,
        condition=data.condition,
    )

    subscriptions[subscription.id] = subscription

    return subscription


def is_extreme_temperature(temperature: float) -> bool:
    return temperature >= 35 or temperature <= 0


def has_upcoming_rain(
    forecasts: list[HourlyForecast],
) -> bool:
    return any(
        forecast.precipitation_probability > 50
        for forecast in forecasts[:6]
    )


def get_9pm_forecast(
    forecasts: list[HourlyForecast],
) -> HourlyForecast | None:
    for forecast in forecasts:
        if "T21:00" in forecast.time:
            return forecast

    return None

def evaluate_subscription(
    subscription: WebhookSubscription,
    weather: WeatherData,
) -> WebhookTrigger | None:

    if subscription.condition == WebhookCondition.EXTREME_TEMP:
        temperature = weather.current.temperature

        if is_extreme_temperature(temperature):
            return WebhookTrigger(
                subscription_id=subscription.id,
                condition=subscription.condition,
                message=(
                    f"Extreme temperature detected: "
                    f"{temperature}°C."
                ),
            )

    elif subscription.condition == WebhookCondition.UPCOMING_RAIN:
        forecasts = weather.hourly.forecasts[:6]

        if has_upcoming_rain(forecasts):
            return WebhookTrigger(
                subscription_id=subscription.id,
                condition=subscription.condition,
                message=(
                    "Rain probability exceeds 50% "
                    "within the upcoming 6 hours."
                ),
            )

    elif subscription.condition == WebhookCondition.DAILY_9PM:
        forecast = get_9pm_forecast(
            weather.hourly.forecasts
        )

        if forecast is not None:
            return WebhookTrigger(
                subscription_id=subscription.id,
                condition=subscription.condition,
                message=(
                    f"21:00 forecast detected. "
                    f"Precipitation probability: "
                    f"{forecast.precipitation_probability}%."
                ),
            )

    return None

def evaluate_subscriptions(
    weather: WeatherData,
) -> list[WebhookTrigger]:

    triggers: list[WebhookTrigger] = []

    for subscription in subscriptions.values():
        trigger = evaluate_subscription(
            subscription,
            weather,
        )

        if trigger is not None:
            triggers.append(trigger)

    return triggers

async def deliver_webhook(
    subscription: WebhookSubscription,
    trigger: WebhookTrigger,
) -> None:
    payload = {
        "subscription_id": subscription.id,
        "condition": trigger.condition.value,
        "message": trigger.message,
    }

    async with httpx.AsyncClient(
        timeout=5.0
    ) as client:
        await client.post(
            str(subscription.destination_url),
            json=payload,
        )

def get_subscription(
    subscription_id: str,
) -> WebhookSubscription | None:
    return subscriptions.get(subscription_id)