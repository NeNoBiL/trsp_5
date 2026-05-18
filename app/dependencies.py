from fastapi import Header, HTTPException, Depends
from typing import Optional
from app.storage import TaskStorage, storage as global_storage


class CurrentUser:
    def __init__(self, user_id: int, role: str = "user"):
        self.id = user_id
        self.role = role


def get_current_user(
    x_user_id: Optional[str] = Header(None, alias="X-User-Id"),
    x_user_role: Optional[str] = Header("user", alias="X-User-Role")
) -> CurrentUser:
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="Missing X-User-Id header")
    try:
        user_id = int(x_user_id)
    except (ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Invalid X-User-Id header")
    return CurrentUser(user_id=user_id, role=x_user_role or "user")


def require_admin(current_user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


def get_storage() -> TaskStorage:
    return global_storage