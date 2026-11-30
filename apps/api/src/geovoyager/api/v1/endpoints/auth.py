from fastapi import APIRouter, Depends, status

from geovoyager.api.v1.dependencies.auth import get_current_user
from geovoyager.api.v1.dependencies.user import get_auth_service # 下面会创建这个依赖
from geovoyager.core.errors import UnauthorizedError
from geovoyager.models.user import User
from geovoyager.schemas.common import ApiResponse
from geovoyager.schemas.user import Token, UserCreate, UserRead
from geovoyager.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=ApiResponse[UserRead], status_code=status.HTTP_201_CREATED)
async def register(
    data: UserCreate,
    service: AuthService = Depends(get_auth_service),
) -> ApiResponse[UserRead]:
    user = await service.register(data)
    return ApiResponse(data=user)


@router.post("/login", response_model=ApiResponse[Token])
async def login(
    data: UserCreate, # 这里复用 UserCreate 的字段，或者用专门的 UserLogin
    service: AuthService = Depends(get_auth_service),
) -> ApiResponse[Token]:
    token = await service.login(data.email, data.password)
    return ApiResponse(data=token)


@router.get("/me", response_model=ApiResponse[UserRead])
async def get_me(
    current_user: User = Depends(get_current_user), # <--- 魔法！自动注入当前登录用户
) -> ApiResponse[UserRead]:
    return ApiResponse(data=UserRead.model_validate(current_user))