import uuid

from fastapi import Depends, Request, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from geovoyager.core.security import decode_token
from geovoyager.db.session import get_session
from geovoyager.models.user import User
from geovoyager.repositories.user import UserRepository

# 定义一个 Bearer Token 的安全方案，FastAPI 会自动在 Swagger 里显示"Authorize"按钮
security = HTTPBearer()


async def get_current_user(
        request: Request,
        credentials: HTTPAuthorizationCredentials = Depends(security),
        session: AsyncSession = Depends(get_session),
) -> User:
    """
    从 Header 中提取 Bearer Token，解析并返回当前用户对象。
    如果 Token 无效或用户不存在，抛出 401。
    """
    token = credentials.credentials
    payload = decode_token(token)

    if payload is None or payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="无效的访问令牌")

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="令牌缺少用户信息")

    # 查数据库
    user_repo = UserRepository(session)
    user = await user_repo.get_by_id(uuid.UUID(user_id))

    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="用户不存在或已被禁用")

    return user