from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from insightpilot.schemas.errors import (
    ErrorDetail,
    ErrorResponse,
    ValidationIssue,
)


STATUS_ERROR_CODES = {
    400: "bad_request",
    401: "unauthorized",
    403: "forbidden",
    404: "not_found",
    409: "conflict",
    422: "validation_error",
    429: "rate_limit_exceeded",
}


def get_request_id(request: Request) -> str | None:

    return getattr(
        request.state,
        "request_id",
        None,
    )


def create_error_response(
    request: Request,
    status_code: int,
    code: str,
    message: str,
    details: list[ValidationIssue] | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:

    error = ErrorResponse(
        error=ErrorDetail(
            code=code,
            message=message,
            details=details or [],
        ),
        request_id=get_request_id(request),
    )

    response = JSONResponse(
        status_code=status_code,
        content=error.model_dump(
            mode="json",
            exclude_none=True,
        ),
        headers=headers,
    )

    request_id = get_request_id(request)

    if request_id:
        response.headers["X-Request-ID"] = request_id

    return response


def install_exception_handlers(app: FastAPI) -> None:

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(
        request: Request,
        exc: StarletteHTTPException,
    ):

        code = STATUS_ERROR_CODES.get(
            exc.status_code,
            "http_error",
        )

        message = (
            exc.detail
            if isinstance(exc.detail, str)
            else "The request could not be completed."
        )

        return create_error_response(
            request=request,
            status_code=exc.status_code,
            code=code,
            message=message,
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ):

        issues = [
            ValidationIssue(
                field=list(error["loc"]),
                message=error["msg"],
                type=error["type"],
            )
            for error in exc.errors()
        ]

        return create_error_response(
            request=request,
            status_code=422,
            code="validation_error",
            message="Request validation failed.",
            details=issues,
        )

    @app.exception_handler(Exception)
    async def unexpected_exception_handler(
        request: Request,
        exc: Exception,
    ):

        # Do not expose internal exception details to users.

        return create_error_response(
            request=request,
            status_code=500,
            code="internal_server_error",
            message="An unexpected server error occurred.",
        )