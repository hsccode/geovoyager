import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: str | None = None
    map_style: Literal["dark", "light", "satellite", "custom"] = "dark"
    is_public: bool = False


class ProjectUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = None
    map_style: Literal["dark", "light", "satellite", "custom"] | None = None
    is_public: bool | None = None


class ProjectRead(BaseModel):
    id: uuid.UUID
    owner_id: uuid.UUID
    name: str
    description: str | None
    map_style: str
    is_public: bool
    view_count: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}  # 支持从 ORM 模型转换


class ProjectListRead(BaseModel):
    items: list[ProjectRead]
    total: int