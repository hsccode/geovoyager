import uuid
from fastapi import UploadFile, HTTPException

from geovoyager.models.track import Track
from geovoyager.repositories.track import TrackRepository
from geovoyager.core.storage import storage_client
from geovoyager.schemas.track import TrackDetailRead, TrackRead
from geovoyager.services.gpx_parser import parse_gpx_content


class TrackService:
    def __init__(self, repo: TrackRepository):
        self.repo = repo

    async def upload_and_parse(
            self,
            project_id: uuid.UUID,
            file: UploadFile,
            owner_id: uuid.UUID
    ) -> TrackRead:
        """上传并解析 GPX 文件"""
        content = await file.read()
        stats = parse_gpx_content(content)
        file_path = await storage_client.save(file)

        track = Track(
            project_id=project_id,
            name=file.filename,
            file_path=file_path,
            distance=stats.distance,
            duration=stats.duration,
            elevation_gain=stats.elevation_gain,
            point_count=stats.point_count,
            points_data=stats.points,
        )

        created = await self.repo.create(track)
        return TrackRead.model_validate(created)

    async def get_track_with_points(self, track_id: uuid.UUID) -> TrackDetailRead:
        """获取轨迹详情（包含所有坐标点）"""
        track = await self.repo.get_by_id(track_id)
        if not track:
            raise HTTPException(status_code=404, detail="轨迹不存在")

        return TrackDetailRead.from_orm_with_points(track)

    async def list_tracks_by_project(self, project_id: uuid.UUID) -> list[TrackRead]:
        """查询项目下的所有轨迹"""
        tracks = await self.repo.list_by_project(project_id)
        return [TrackRead.model_validate(t) for t in tracks]