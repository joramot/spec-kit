import uuid

from fastapi import Depends, HTTPException, status

from src.core.auth import current_active_user
from src.models.user import Role, User


def require_roles(*allowed_roles: Role):
    """Factory returning a dependency that enforces role membership."""

    async def dependency(current_user: User = Depends(current_active_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{current_user.role}' is not permitted for this operation.",
            )
        return current_user

    return dependency


# Convenience singletons
require_admin = require_roles(Role.administrator)
require_tech = require_roles(Role.administrator, Role.technician)
require_any_role = require_roles(Role.administrator, Role.technician, Role.auditor)


def check_plant_access(user: User, plant_id: uuid.UUID) -> None:
    """Raise HTTP 403 if a plant-scoped user accesses a different plant.

    Users with user.plant_id = None are org-level admins — they can access all plants.
    """
    if user.plant_id is not None and user.plant_id != plant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access to this plant is not permitted for your account.",
        )
