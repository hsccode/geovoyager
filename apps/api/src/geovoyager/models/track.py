import uuid
from sqlalchemy import ForeignKey, Integer, Float, String, JSON
from sqlalchemy.orm import Mapped, mapped_column

from geovoyager.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Track(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """轨迹表"""
    __tablename__ = "tracks"

    project_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)  # 本地文件路径

    # 解析后的数据
    distance: Mapped[float] = mapped_column(Float, default=0.0)  # 米
    duration: Mapped[int] = mapped_column(Integer, default=0)  # 秒
    elevation_gain: Mapped[float] = mapped_column(Float, default=0.0)  # 米
    point_count: Mapped[int] = mapped_column(Integer, default=0)

    # 存储所有轨迹点的 JSON 数据
    points_data: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
        default=list
    )
