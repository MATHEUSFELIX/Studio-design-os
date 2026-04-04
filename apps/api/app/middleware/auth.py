from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from datetime import datetime, timezone
from uuid import UUID

from app.config import get_settings
from app.middleware.error_handler import UnauthorizedError, ForbiddenError

settings = get_settings()
security = HTTPBearer()


class CurrentUser:
    def __init__(self, user_id: UUID, brand_id: UUID, role: str, email: str):
        self.user_id = user_id
        self.brand_id = brand_id
        self.role = role
        self.email = email


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> CurrentUser:
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
        user_id = payload.get("sub")
        brand_id = payload.get("brand_id")
        role = payload.get("role")
        email = payload.get("email")
        exp = payload.get("exp")

        if not all([user_id, brand_id, role]):
            raise UnauthorizedError("Invalid token payload")

        if exp and datetime.fromtimestamp(exp, tz=timezone.utc) < datetime.now(timezone.utc):
            raise UnauthorizedError("Token expired")

        return CurrentUser(
            user_id=UUID(user_id),
            brand_id=UUID(brand_id),
            role=role,
            email=email or "",
        )
    except JWTError:
        raise UnauthorizedError("Invalid token")


def require_role(*allowed_roles: str):
    async def role_checker(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if user.role not in allowed_roles:
            raise ForbiddenError(f"Role '{user.role}' not allowed. Required: {allowed_roles}")
        return user
    return role_checker


def require_brand_scope(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    return user
