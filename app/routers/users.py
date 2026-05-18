from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import get_current_user, CurrentUser
from app.schemas import UserResponse

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: CurrentUser = Depends(get_current_user)):
    return UserResponse(id=current_user.id, role=current_user.role)


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    current_user: CurrentUser = Depends(get_current_user)
):
    if user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    return UserResponse(id=user_id, role="user")