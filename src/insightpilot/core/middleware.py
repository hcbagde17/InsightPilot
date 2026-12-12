import logging

from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, Request


logger = logging.getLogger("insightpilot.http")


def install_request_middleware(app: FastAPI) -> None:

    @app.middleware("http")
    async def request_context_middleware(
        request: Request,
        call_next,
    ):

        request_id = str(uuid4())

        request.state.request_id = request_id

        start_time = perf_counter()

        try:

            response = await call_next(request)

        except Exception:

            duration = (
                perf_counter() - start_time
            ) * 1000

            logger.exception(
                "Request failed | id=%s | method=%s | path=%s | duration=%.2fms",
                request_id,
                request.method,
                request.url.path,
                duration,
            )

            raise

        duration = (
            perf_counter() - start_time
        ) * 1000

        response.headers["X-Request-ID"] = request_id

        logger.info(
            "Request completed | id=%s | method=%s | path=%s | status=%s | duration=%.2fms",
            request_id,
            request.method,
            request.url.path,
            response.status_code,
            duration,
        )

        return response