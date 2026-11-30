import uuid

from fastapi import APIRouter, Depends, Query, status
from geovoyager.api.v1.dependencies.auth import get_current_user
from geovoyager.models.user import User

# 从新的 dependencies 文件导入
from geovoyager.api.v1.dependencies.projects import get_project_service
from geovoyager.schemas.common import ApiResponse
from geovoyager.schemas.project import (
    ProjectCreate,
    ProjectListRead,
    ProjectRead,
    ProjectUpdate,
)
from geovoyager.services.project import ProjectService

router = APIRouter(prefix="/projects", tags=["projects"])



@router.post("", response_model=ApiResponse[ProjectRead], status_code=201)
async def create_project(
    data: ProjectCreate,
    current_user: User = Depends(get_current_user),  # ← 强制登录
    service: ProjectService = Depends(get_project_service),
) -> ApiResponse[ProjectRead]:
    project = await service.create(data, owner_id=current_user.id)
    return ApiResponse(data=project)


@router.get("", response_model=ApiResponse[ProjectListRead])
async def list_projects(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100, alias="pageSize"),
    name: str | None = Query(None),
    current_user: User = Depends(get_current_user),  # ← 强制登录
    service: ProjectService = Depends(get_project_service),
) -> ApiResponse[ProjectListRead]:
    offset = (page - 1) * page_size
    items, total = await service.list_my_projects(
        owner_id=current_user.id,  # ← 只查我的
        name_contains=name,
        limit=page_size,
        offset=offset
    )
    return ApiResponse(data=ProjectListRead(items=items, total=total))


@router.get(
    "/{project_id}",
    response_model=ApiResponse[ProjectRead],
)
async def get_project(
        project_id: uuid.UUID,
        service: ProjectService = Depends(get_project_service),
) -> ApiResponse[ProjectRead]:
    """获取单个项目详情，并自动增加浏览次数"""
    project = await service.get_by_id(project_id)
    # 异步增加浏览次数（不阻塞当前响应）
    await service.increment_view(project_id)
    return ApiResponse(data=project)


@router.patch("/{project_id}", response_model=ApiResponse[ProjectRead])
async def update_project(
    project_id: uuid.UUID,
    data: ProjectUpdate,
    current_user: User = Depends(get_current_user),  # ← 强制登录
    service: ProjectService = Depends(get_project_service),
) -> ApiResponse[ProjectRead]:
    project = await service.update(project_id, data, current_user_id=current_user.id)
    return ApiResponse(data=project)


@router.delete("/{project_id}", status_code=204)
async def delete_project(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),  # ← 强制登录
    service: ProjectService = Depends(get_project_service),
) -> None:
    await service.delete(project_id, current_user_id=current_user.id)
