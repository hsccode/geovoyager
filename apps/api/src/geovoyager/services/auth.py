import uuid
from geovoyager.core.errors import ConflictError, UnauthorizedError
from geovoyager.core.security import create_access_token, create_refresh_token, hash_password, verify_password
from geovoyager.models.user import User
from geovoyager.repositories.user import UserRepository
from geovoyager.schemas.user import Token, UserCreate, UserRead


class AuthService:
    def __init__(self, repo: UserRepository) -> None:
        self.repo = repo

    async def register(self, data: UserCreate) -> UserRead:
        # 1. 检查邮箱是否已存在
        existing_user = await self.repo.get_by_email(data.email)
        if existing_user:
            raise ConflictError("该邮箱已被注册", details={"email": data.email})

        # 2. 创建用户（密码必须哈希！）
        user = User(
            email=data.email,
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
        )
        created_user = await self.repo.create(user)
        return UserRead.model_validate(created_user)

    async def login(self, email: str, password: str) -> Token:
        # 1. 查找用户
        user = await self.repo.get_by_email(email)
        if not user or not user.is_active:
            raise UnauthorizedError("邮箱或密码错误")

        # 2. 验证密码
        if not verify_password(password, user.hashed_password):
            raise UnauthorizedError("邮箱或密码错误")

        # 3. 生成 Token
        access_token = create_access_token(subject=user.id)
        refresh_token = create_refresh_token(subject=user.id)

        return Token(access_token=access_token, refresh_token=refresh_token)