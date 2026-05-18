from fastapi import APIRouter, Depends, HTTPException, status
from app.dependencies import require_admin, CurrentUser, get_storage
from app.storage import TaskStorage
from app.schemas import AdminStatsResponse, TaskResponse

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStatsResponse)
def get_stats(
    current_user: CurrentUser = Depends(require_admin),
    storage: TaskStorage = Depends(get_storage)
):
    return storage.get_stats()


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_task(
    task_id: int,
    current_user: CurrentUser = Depends(require_admin),
    storage: TaskStorage = Depends(get_storage)
):
    if not storage.delete_any(task_id):
        raise HTTPException(status_code=404, detail="Task not found")