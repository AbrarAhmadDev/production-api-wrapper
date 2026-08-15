from fastapi import APIRouter, Request
from core.config import RATE_LIMIT
from core.limiter import limiter
from services.weather_client import get_weather
from services.weather_models import WeatherData
from services.webhook_engine import create_subscription
from fastapi import BackgroundTasks
from services.webhook_engine import (
    evaluate_subscriptions,
)
from services.webhook_models import (
    WebhookSubscription,
    WebhookSubscriptionCreate,
)
from fastapi import BackgroundTasks
from services.webhook_engine import (
    deliver_webhook,
    evaluate_subscriptions,
    get_subscription,
)

router = APIRouter(
    prefix="/api/v1",
    tags=["API"],
)


@router.get("/health")
async def health_check():
    return {"status": "ok"}

@router.get("/weather", response_model=WeatherData,)
@limiter.limit(RATE_LIMIT) #type:ignore
async def weather(request: Request, latitude: float,longitude: float,):
    return await get_weather(
        latitude=latitude,
        longitude=longitude,
    )

@router.post("/webhooks/subscribe", response_model=WebhookSubscription,)
async def subscribe_webhook(
    subscription: WebhookSubscriptionCreate,
):
    return create_subscription(subscription)

@router.post("/webhooks/evaluate")
async def evaluate_webhooks( # type: ignore
    background_tasks: BackgroundTasks,
    latitude: float,
    longitude: float,
):
    weather = await get_weather(
        latitude=latitude,
        longitude=longitude,
    )

    triggers = evaluate_subscriptions(weather)

    for trigger in triggers:
        subscription = get_subscription(
            trigger.subscription_id
        )

        if subscription is not None:
            background_tasks.add_task(
                deliver_webhook,
                subscription,
                trigger,
            )

    return {
        "trigger_count": len(triggers),
        "triggers": triggers,
    } # type: ignore