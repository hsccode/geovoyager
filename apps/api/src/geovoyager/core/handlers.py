from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.responses import JSONResponse

from geovoyager.core.errors import AppError, ErrorCode
from geovoyager.core.logging import get_logger
from geovoyager.schemas.common import ApiResponse, ErrorBody

logger = get_logger(__name__)


def _envelope(request: Request, error: ErrorBody, status: int) -> JSONResponse:
    rid = getattr(request.state, "request_id", None)
    body = ApiResponse[None](success=False, error=error, request_id=rid)
    return JSONResponse(status_code=status, content=body.model_dump(exclude_none=True))


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def _app_error(request: Request, exc: AppError) -> JSONResponse:
        logger.warning("app.error", code=exc.code, detail=exc.message, status=exc.status)
        return _envelope(
            request, ErrorBody(code=exc.code, message=exc.message, details=exc.details), exc.status
        )

    @app.exception_handler(RequestValidationError)
    async def _validation(request: Request, exc: RequestValidationError) -> JSONResponse:
        details = {"errors": [
            {"field": ".".join(str(x) for x in e["loc"][1:]), "msg": e["msg"]}
            for e in exc.errors()
        ]}
        return _envelope(
            request,
            ErrorBody(code=ErrorCode.VALIDATION_ERROR, message="参数校验失败", details=details),
            422,
        )

    @app.exception_handler(StarletteHTTPException)
    async def _http(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        return _envelope(
            request, ErrorBody(code=f"HTTP.{exc.status_code}", message=str(exc.detail)), exc.status_code
        )

    @app.exception_handler(Exception)
    async def _unhandled(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("app.unhandled_error", exc_type=type(exc).__name__)
        return _envelope(request, ErrorBody(code=ErrorCode.INTERNAL_ERROR, message="服务内部错误"), 500)