from fastapi import FastAPI
from core.limiter import limiter
from setup.routers_init import register_routers
from setup.handlers_init import register_handlers


def create_app() -> FastAPI:
    app = FastAPI(
        title="Production Weather Wrapper Proxy",
        description="A production-grade weather API wrapper.",
        version="1.0.0",
    )

    app.state.limiter = limiter

    register_routers(app)
    register_handlers(app)

    return app