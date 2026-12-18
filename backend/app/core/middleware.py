import logging
from time import perf_counter
from uuid import uuid4

from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import RequestResponseEndpoint

logger = logging.getLogger("liferag")


async def request_logging_middleware(
    request: Request,
    call_next: RequestResponseEndpoint,
) -> Response:
    request_id = uuid4().hex

    request.state.request_id = request_id

    start_time = perf_counter()

    error_type = None

    try:
        response = await call_next(request)

        # Catch unexpected application errors at the HTTP boundary.
    # Return a safe response without exposing internal exception details.
    except Exception as exc:  # noqa: BLE001
        error_type = type(exc).__name__

        response = JSONResponse(
            status_code=500,
            content={
                "detail": "Internal server error",
                "request_id": request_id,
            },
        )

    duration_ms = round(
        (perf_counter() - start_time) * 1000,
        2,
    )

    response.headers["X-Request-ID"] = request_id

    route = request.scope.get("route")
    route_path = getattr(route, "path", "unmatched")

    log_fields = {
        "request_id": request_id,
        "method": request.method,
        "path": route_path,
        "status_code": response.status_code,
        "duration_ms": duration_ms,
    }

    if error_type:
        log_fields["error_type"] = error_type

    if response.status_code >= 500:
        logger.error("http_request", extra=log_fields)
    elif response.status_code >= 400:
        logger.warning("http_request", extra=log_fields)
    else:
        logger.info("http_request", extra=log_fields)

    return response
