from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Literal, Optional
from enum import Enum


class TaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=80)
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.TODO
    priority: int = Field(..., ge=1, le=5)

    @field_validator('title')
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('title cannot be empty or whitespace')
        return v


class TaskUpdateStatus(BaseModel):
    status: TaskStatus


class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    status: TaskStatus
    priority: int
    owner_id: int

    model_config = ConfigDict(from_attributes=True)


class UserResponse(BaseModel):
    id: int
    role: str


class HealthResponse(BaseModel):
    status: str
    env: str


class RoomUsersResponse(BaseModel):
    room_id: str
    users: list[str]


class WebSocketMessage(BaseModel):
    type: str
    text: Optional[str] = None


class WebSocketError(BaseModel):
    type: str
    detail: str


class AdminStatsResponse(BaseModel):
    total_tasks: int
    by_status: dict[str, int]