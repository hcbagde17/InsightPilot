from fastapi import FastAPI

from insightpilot.api.v1.health import router as health_router
from insightpilot.core.config import get_settings
from insightpilot.core.logging import configure_logging


def create_app() -> FastAPI:
    """
    Application factory.

    Creates and configures the FastAPI application.
    """

    settings = get_settings()

    configure_logging(settings.log_level)

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="AI-powered Data Science Copilot",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.include_router(
        health_router,
        prefix=settings.api_v1_prefix,
    )

    return app


app = create_app()
