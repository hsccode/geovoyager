import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


# 注意：如果要使用 EmailStr，需要安装 email-validator: uv add email-validator
# 这里为了简单，先用普通 str 并加正则校验，或者你直接 uv add email-validator 然后用 EmailStr

class UserCreate(BaseModel):
    email: EmailStr = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)
    full_name: str | None = Field(None, max_length=100)

class UserRead(BaseModel):
    id: uuid.UUID
    email: str
    full_name: str | None
    is_active: bool
    created_at: datetime
    model_config = {"from_attributes": True}

class UserLogin(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

