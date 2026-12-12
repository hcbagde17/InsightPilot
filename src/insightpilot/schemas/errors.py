from pydantic import BaseModel, Field


class ValidationIssue(BaseModel):

    field: list[str | int]

    message: str

    type: str


class ErrorDetail(BaseModel):

    code: str

    message: str

    details: list[ValidationIssue] = Field(
        default_factory=list
    )


class ErrorResponse(BaseModel):

    error: ErrorDetail

    request_id: str | None = None