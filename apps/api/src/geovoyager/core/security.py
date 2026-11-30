from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from geovoyager.core.config import get_settings

# 初始化工具
ph = PasswordHasher()
settings = get_settings()


# 密码处理
def hash_password(password: str) -> str:
    """将明文密码哈希"""
    return ph.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    try:
        # ✅ 正确顺序：第一个参数是数据库里的 hash，第二个是用户输入的明文
        return ph.verify(hashed_password, plain_password)
    except VerifyMismatchError:
        return False
    except Exception:
        # 防止其他异常（比如 InvalidHashError）导致 500，统一返回 False
        return False


# JWT处理
def create_access_token(subject: str | int | None, expires_delta: timedelta | None = None) -> str:
    """生成 Access Token，subject 通常是用户唯一标识（如 user_id）。"""
    if subject is None:
        raise ValueError("subject 不能为空")

    settings = get_settings()
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=settings.access_token_expire_minutes))

    to_encode = {
        "sub": str(subject),
        "type": "access",
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_refresh_token(subject: str | Any, expires_delta: timedelta | None = None) -> str:
    """生成 Refresh Token"""
    if subject is None:
        raise ValueError("subject 不能为空")

    settings = get_settings()
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=settings.access_token_expire_minutes))

    to_encode = {
        "sub": str(subject),
        "type": "access",
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> dict | None:
    """解析 Token，失败返回 None"""
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        return payload
    except jwt.PyJWTError:
        return None

