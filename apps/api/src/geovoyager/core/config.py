from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseModel):
    name: str = "GeoVoyager API"
    env: Literal["local", "test", "staging", "prod"] = "local"
    debug: bool = False
    api_prefix: str = "/api/v1"


class LogSettings(BaseModel):
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    json_logs: bool = False  # 本地彩色控制台，线上 JSON 方便采集


class CORSSettings(BaseModel):
    origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])


class Settings(BaseSettings):  # ⚠️ 注意：这里必须是 BaseSettings
    model_config = SettingsConfigDict(
        # 使用绝对路径确保无论在哪里运行（如 alembic）都能找到 .env
        env_file=Path(__file__).resolve().parent.parent.parent.parent / ".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )

    app: AppSettings = AppSettings()
    log: LogSettings = LogSettings()
    cors: CORSSettings = CORSSettings()

    # 顶层字段，直接从环境变量 DATABASE_URL 读取
    database_url: str | None = None
    redis_url: str | None = None

    # JWT 配置
    jwt_secret_key: str = "your-super-secret-key-change-in-prod"  # 生产环境必须换！
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    @property
    def is_prod(self) -> bool:
        return self.app.env in ("staging", "prod")

    @model_validator(mode="after")
    def validate_prod_security(self) -> "Settings":
        if self.is_prod and self.app.debug:
            raise ValueError("生产环境严禁开启 debug 模式")
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """进程内单例。测试时可通过 get_settings.cache_clear() 重置"""
    return Settings()
