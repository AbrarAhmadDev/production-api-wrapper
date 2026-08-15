from fastapi import FastAPI,Request
from fastapi.responses import JSONResponse
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler

from services.weather_client import (
    InvalidCoordinatesError,
    WeatherUpstreamError,
    WeatherUpstreamTimeoutError,
)

def register_handlers(app: FastAPI) -> None:

    app.add_exception_handler(
        RateLimitExceeded,
        _rate_limit_exceeded_handler, # type: ignore
    )

    @app.exception_handler(InvalidCoordinatesError)
    async def invalid_coordinates_handler(
        request: Request,
        exc: InvalidCoordinatesError,
    ):
        return JSONResponse(
            status_code=400,
            content={
                "request": str(request.url),
                "error": "invalid_coordinates",
                "message": str(exc),
            },
        )

    @app.exception_handler(WeatherUpstreamTimeoutError)
    async def upstream_timeout_handler(
        request: Request,
        exc: WeatherUpstreamTimeoutError,
    ):
        return JSONResponse(
            status_code=504,
            content={
                "error": "upstream_timeout",
                "message": str(exc),
            },
        )

    @app.exception_handler(WeatherUpstreamError)
    async def upstream_error_handler(
        request: Request,
        exc: WeatherUpstreamError,
    ):
        return JSONResponse(
            status_code=502,
            content={
                "error": "upstream_error",
                "message": str(exc),
            },
        )