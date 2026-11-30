import uuid
from datetime import datetime
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


class TrackRead(BaseModel):
    id: uuid.UUID
    project_id: uuid.UUID
    name: str
    file_path: str
    distance: float
    duration: int
    elevation_gain: float
    point_count: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TrackPoint(BaseModel):
    """单个轨迹点"""
    lat: float
    lon: float
    ele: float = 0.0
    time: Optional[str] = None


class TrackDetailRead(TrackRead):
    """包含完整轨迹点数据的详情"""
    points: List[TrackPoint] = []

    @classmethod
    def from_orm_with_points(cls, track) -> "TrackDetailRead":
        """从 ORM 对象创建，并解析 points_data"""
        data = cls.model_validate(track)
        # 把 JSON 字符串/列表转换成 TrackPoint 对象
        if track.points_data:
            data.points = [TrackPoint(**p) for p in track.points_data]
        return data