from fastapi import APIRouter, Depends, Response, status
from fastapi_users import schemas

from src.core.auth import auth_backend, current_active_user, fastapi_users
from src.models.user import User

router = APIRouter(prefix="/auth", tags=["auth"])

# fastapi-users built-in routes: POST /login, POST /logout
router.include_router(fastapi_users.get_auth_router(auth_backend))


class UserRead(schemas.BaseUser[str]):
    full_name: str
    role: str
    plant_id: str | None = None

    class Config:
        from_attributes = True


@router.get("/me", response_model=UserRead)
async def get_me(current_user: User = Depends(current_active_user)):
    """Return current authenticated user profile."""
    return current_user
