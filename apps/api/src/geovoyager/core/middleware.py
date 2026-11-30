# (注入 request_id)

import time
from uuid import uuid4

import structlog
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from geovoyager.core.logging import get_logger

logger = get_logger(__name__)
REQUEST_ID_HEADER = "X-Request-ID"


class RequestContextMiddleware(BaseHTTPMiddleware):
    """给请求头上加一个请求的id，并且记录请求时间"""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        request_id = request.headers.get(REQUEST_ID_HEADER) or uuid4().hex
        request.state.request_id = request_id

        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(
            request_id=request_id, method=request.method, path=request.url.path
        )

        start = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception as exc:
            # 关键：记录真正的异常堆栈
            logger.exception("http.request.failed", exc_info=exc)
            raise  # 重新抛出，让 FastAPI 的全局异常处理器接管
        finally:
            duration_ms = round((time.perf_counter() - start) * 1000, 2)
            # 安全地获取 status_code
            status_code = getattr(response, "status_code", "error") if 'response' in locals() else "error"
            logger.info("http.request.finished", duration_ms=duration_ms, status_code=status_code)

        response.headers[REQUEST_ID_HEADER] = request_id
        return response
