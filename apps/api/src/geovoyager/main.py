from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from geovoyager.api.v1.router import api_router
from geovoyager.core.config import get_settings
from geovoyager.core.handlers import register_exception_handlers
from geovoyager.core.logging import get_logger, setup_logging
from geovoyager.core.middleware import RequestContextMiddleware
from geovoyager.schemas.common import ApiResponse

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    logger.info("app.startup", env=settings.app.env, name=settings.app.name)
    # Phase 1: 这里将初始化 DB 引擎和 Redis 连接池
    yield
    logger.info("app.shutdown")
    # Phase 1: 这里将释放连接


def create_app() -> FastAPI:
    settings = get_settings()
    setup_logging(settings.log.level, settings.log.json)

    app = FastAPI(
        title=settings.app.name,
        debug=settings.app.debug,
        lifespan=lifespan,
        docs_url=None if settings.is_prod else "/docs",
        openapi_url=None if settings.is_prod else "/openapi.json",
    )

    app.add_middleware(RequestContextMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors.origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID"],
    )

    register_exception_handlers(app)
    app.include_router(api_router, prefix=settings.app.api_prefix)

    return app


app = create_app()