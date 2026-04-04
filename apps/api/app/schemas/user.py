from pydantic import BaseModel, EmailStr
from uuid import UUID
from datetime import datetime


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    brand_id: UUID
    user_name: str
    email: str
    password: str
    role: str = "designer"


class UserResponse(BaseModel):
    user_id: UUID
    brand_id: UUID
    user_name: str
    email: str
    role: str
    created_at: datetime

    model_config = {"from_attributes": True}
