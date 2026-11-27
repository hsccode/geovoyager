from typing import Any, Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")

class ErrorBody(BaseModel):
    code: str
    message: str
    details: dict[str, Any] | None = None


class ApiResponse(BaseModel, Generic[T]):
    """
    成功: {"success": true, "data": {...}, "request_id": "xxx"}
    失败: {"success": false, "error": {"code": "...", "message": "..."}, "request_id": "xxx"}
    """
    success: bool = True
    data: T | None = None
    error: ErrorBody | None = None
    request_id: str | None = None