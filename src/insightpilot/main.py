from fastapi import FastAPI

from insightpilot.api.v1.router import router as api_v1_router
from insightpilot.core.config import get_settings
from insightpilot.core.logging import configure_logging
from insightpilot.core.error_handlers import install_exception_handlers
from insightpilot.core.middleware import install_request_middleware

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
        openapi_tags=[
            {
                "name": "Health",
                "description": "Application health and availability.",
            },
            {
                "name": "Workspaces",
                "description": "Manage user-owned analytical workspaces.",
            },
            {
                "name": "Datasets",
                "description": "Upload and manage analytical datasets.",
            },
            {
                "name": "Analysis",
                "description": "Execute data science operations.",
            },
        ],
    )
    install_exception_handlers(app)

    install_request_middleware(app)

    app.include_router(
        api_v1_router,
        prefix=settings.api_v1_prefix,
    )
    
    return app


app = create_app()
