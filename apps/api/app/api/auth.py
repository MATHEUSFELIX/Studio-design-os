from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jose import jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone

from app.database import get_db
from app.config import get_settings
from app.models.user import User
from app.schemas.user import LoginRequest, TokenResponse, UserCreate, UserResponse
from app.schemas.common import APIResponse
from app.middleware.error_handler import UnauthorizedError, ValidationError
from app.middleware.auth import get_current_user, CurrentUser

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
settings = get_settings()


def create_token(data: dict, expires_delta: timedelta) -> str:
    to_encode = data.copy()
    to_encode["exp"] = datetime.now(timezone.utc) + expires_delta
    return jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


@router.post("/login", response_model=APIResponse)
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == body.email))
    user = result.scalar_one_or_none()

    if not user or not pwd_context.verify(body.password, user.password_hash):
        raise UnauthorizedError("Invalid email or password")

    token_data = {
        "sub": str(user.user_id),
        "brand_id": str(user.brand_id),
        "role": user.role,
        "email": user.email,
    }

    access_token = create_token(token_data, timedelta(minutes=settings.jwt_access_token_expire_minutes))
    refresh_token = create_token(token_data, timedelta(days=settings.jwt_refresh_token_expire_days))

    return APIResponse(data=TokenResponse(access_token=access_token, refresh_token=refresh_token))


@router.post("/register", response_model=APIResponse)
async def register(body: UserCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == body.email))
    if existing.scalar_one_or_none():
        raise ValidationError("Email already registered")

    user = User(
        brand_id=body.brand_id,
        user_name=body.user_name,
        email=body.email,
        password_hash=pwd_context.hash(body.password),
        role=body.role,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)

    return APIResponse(data=UserResponse.model_validate(user))


@router.get("/me", response_model=APIResponse)
async def get_me(
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.user_id == current_user.user_id))
    user = result.scalar_one_or_none()
    return APIResponse(data=UserResponse.model_validate(user))
