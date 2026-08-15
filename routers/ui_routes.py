from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from core.config import RATE_LIMIT
from core.limiter import limiter
from services.weather_client import get_weather


router = APIRouter(tags=["UI"])

templates = Jinja2Templates(directory="templates")


@router.get("/")
async def dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
    )


@router.get("/api/ui/weather")
@limiter.limit(RATE_LIMIT) # type: ignore
async def ui_weather(
    request: Request,
    latitude: float,
    longitude: float,
):
    print("Executed")
    weather = await get_weather(
        latitude=latitude,
        longitude=longitude,
    )

    return templates.TemplateResponse(
        request=request,
        name="partials/weather_card.html",
        context={
            "weather": weather,
        },
    )