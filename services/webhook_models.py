from enum import Enum

from pydantic import BaseModel, HttpUrl


class WebhookCondition(str, Enum):
    EXTREME_TEMP = "EXTREME_TEMP"
    UPCOMING_RAIN = "UPCOMING_RAIN"
    DAILY_9PM = "DAILY_9PM"


class WebhookSubscriptionCreate(BaseModel):
    destination_url: HttpUrl
    condition: WebhookCondition


class WebhookSubscription(BaseModel):
    id: str
    destination_url: HttpUrl
    condition: WebhookCondition

class WebhookTrigger(BaseModel):
    subscription_id: str
    condition: WebhookCondition
    message: str