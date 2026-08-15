from fastapi import FastAPI
from routers.api_routes import router as api_router
from routers.ui_routes import router as ui_router

def register_routers(app: FastAPI) -> None:
    app.include_router(api_router)
    app.include_router(ui_router)