from fastapi import APIRouter

from geovoyager.api.v1.endpoints import projects, auth, tracks
from geovoyager.core.errors import NotFoundError
from geovoyager.schemas.common import ApiResponse

api_router = APIRouter()


@api_router.get("/health", response_model=ApiResponse[dict[str, str]], tags=["system"])
async def health() -> ApiResponse[dict[str, str]]:
    return ApiResponse(data={"status": "ok", "service": "geovoyager-api"})


@api_router.get("/_debug/not-found", include_in_schema=False)
async def debug_not_found() -> None:
    raise NotFoundError("轨迹项目不存在", details={"project_id": "test-123"})


@api_router.get("/_debug/boom", include_in_schema=False)
async def debug_boom() -> None:
    raise RuntimeError("模拟未预期的系统级崩溃")


# 注册业务路由
api_router.include_router(auth.router)
api_router.include_router(projects.router)
api_router.include_router(tracks.router)