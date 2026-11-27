from enum import StrEnum
from http import HTTPStatus
from typing import Any


class ErrorCode(StrEnum):
    INTERNAL_ERROR = "COMMON.INTERNAL_ERROR"
    VALIDATION_ERROR = "COMMON.VALIDATION_ERROR"
    NOT_FOUND = "COMMON.NOT_FOUND"
    PERMISSION_DENIED = "COMMON.PERMISSION_DENIED"
    RATE_LIMITED = "COMMON.RATE_LIMITED"
    CONFLICT = "COMMON.CONFLICT"
    UNAUTHORIZED = "AUTH.UNAUTHORIZED"


class AppError(Exception):
    """所有可预期业务异常的基类"""
    code: ErrorCode = ErrorCode.INTERNAL_ERROR
    status: int = HTTPStatus.INTERNAL_SERVER_ERROR
    message: str = "服务内部错误"

    def __init__(
        self,
        message: str | None = None,
        *,
        code: ErrorCode | None = None,
        status: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.message = message or self.message
        self.code = code or self.code
        self.status = status or self.status
        self.details = details or {}
        super().__init__(self.message)


class NotFoundError(AppError):
    code = ErrorCode.NOT_FOUND
    status = HTTPStatus.NOT_FOUND
    message = "请求的资源不存在"


class ConflictError(AppError):
    code = ErrorCode.CONFLICT
    status = HTTPStatus.CONFLICT
    message = "资源状态冲突"


class PermissionDeniedError(AppError):
    code = ErrorCode.PERMISSION_DENIED
    status = HTTPStatus.FORBIDDEN
    message = "没有操作权限"


class UnauthorizedError(AppError):
    code = ErrorCode.UNAUTHORIZED
    status = HTTPStatus.UNAUTHORIZED
    message = "未认证或凭证已失效"