from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import Optional
from app.schemas import TaskCreate, TaskResponse, TaskUpdateStatus, TaskStatus
from app.dependencies import get_current_user, CurrentUser, get_storage
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=TaskResponse)
def create_task(
    task: TaskCreate,
    current_user: CurrentUser = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    return storage.create(
        title=task.title,
        description=task.description,
        status=task.status,
        priority=task.priority,
        owner_id=current_user.id
    )


@router.get("", response_model=list[TaskResponse])
def list_tasks(
    current_user: CurrentUser = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
    status_filter: Optional[TaskStatus] = Query(None, alias="status"),
    min_priority: Optional[int] = Query(None, ge=1, le=5)
):
    return storage.get_all(
        owner_id=current_user.id,
        status=status_filter,
        min_priority=min_priority
    )


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    current_user: CurrentUser = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    task = storage.get_by_id(task_id, current_user.id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}/status", response_model=TaskResponse)
def update_task_status(
    task_id: int,
    status_update: TaskUpdateStatus,
    current_user: CurrentUser = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    task = storage.update_status(task_id, current_user.id, status_update.status)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    current_user: CurrentUser = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    if not storage.delete(task_id, current_user.id):
        raise HTTPException(status_code=404, detail="Task not found")