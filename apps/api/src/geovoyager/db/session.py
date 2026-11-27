from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from geovoyager.core.config import get_settings


def create_engine() -> AsyncEngine:
    settings = get_settings()
    if settings.database_url is None:
        raise RuntimeError("DATABASE_URL 未配置")

    return create_async_engine(
        str(settings.database_url),
        echo=settings.app.debug,  # 开发环境打印 SQL
        pool_size=20,
        max_overflow=10,
        pool_pre_ping=True,  # 自动检测断开的连接
    )


engine = create_engine()

async_session_factory = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,  # 提交后不清空属性，避免 lazy load 问题
)


async def get_session() -> AsyncIterator[AsyncSession]:
    """FastAPI 依赖注入用的 session 生成器"""
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise