from typing import Literal
from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: Literal["Ok"]
    service: str
    environment: str
