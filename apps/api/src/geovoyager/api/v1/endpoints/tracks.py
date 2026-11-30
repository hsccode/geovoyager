import uuid
from fastapi import APIRouter, Depends, UploadFile, HTTPException

from geovoyager.api.v1.dependencies.auth import get_current_user
from geovoyager.api.v1.dependencies.track import get_track_service
from geovoyager.models.user import User
from geovoyager.schemas.common import ApiResponse
from geovoyager.schemas.track import TrackDetailRead, TrackRead
from geovoyager.services.track import TrackService

router = APIRouter(prefix="/tracks", tags=["tracks"])


@router.post(
    "/projects/{project_id}/upload",
    response_model=ApiResponse[TrackRead],
    status_code=201,
)
async def upload_track(
    project_id: uuid.UUID,
    file: UploadFile,
    current_user: User = Depends(get_current_user),
    service: TrackService = Depends(get_track_service),
) -> ApiResponse[TrackRead]:
    """上传 GPX 文件并解析"""
    track = await service.upload_and_parse(project_id, file, current_user.id)
    return ApiResponse(data=track)


@router.get(
    "/{track_id}/points",
    response_model=ApiResponse[TrackDetailRead],
)
async def get_track_points(
    track_id: uuid.UUID,
    service: TrackService = Depends(get_track_service),
) -> ApiResponse[TrackDetailRead]:
    """获取轨迹详情（包含所有坐标点）"""
    track = await service.get_track_with_points(track_id)
    return ApiResponse(data=track)


@router.get(
    "/projects/{project_id}/list",
    response_model=ApiResponse[list[TrackRead]],
)
async def list_project_tracks(
    project_id: uuid.UUID,
    service: TrackService = Depends(get_track_service),
) -> ApiResponse[list[TrackRead]]:
    """查询项目下的所有轨迹"""
    tracks = await service.list_tracks_by_project(project_id)
    return ApiResponse(data=tracks)