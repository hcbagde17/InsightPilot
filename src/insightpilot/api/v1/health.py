from typing import Annotated
from fastapi import APIRouter, Depends
from insightpilot.core.config import Settings, get_settings
from insightpilot.schemas.health import HealthResponse

router = APIRouter(
    prefix="/health",
    tags=["Health"],
)


@router.get("/live", response_model=HealthResponse)
def liveliness(
    settings: Annotated[Settings, Depends(get_settings)],
) -> HealthResponse:
    return HealthResponse(status="Ok", service=settings.app_name, environment=settings.environment)
