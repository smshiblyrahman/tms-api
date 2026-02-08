from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.models.task import TaskStatus, TaskPriority
from app.schemas.user import UserResponse
from app.schemas.team import TeamResponse

class TaskBase(BaseModel):
    title: str = Field(..., min_length=5, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    status: Optional[TaskStatus] = TaskStatus.todo
    priority: Optional[TaskPriority] = TaskPriority.medium
    deadline: Optional[datetime] = None

class TaskCreate(TaskBase):
    team_id: str
    assignee_id: Optional[str] = None

class TaskUpdate(TaskBase):
    title: Optional[str] = Field(None, min_length=5, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    team_id: Optional[str] = None
    assignee_id: Optional[str] = None

class TaskStatusUpdate(BaseModel):
    status: TaskStatus

class TaskAssign(BaseModel):
    assignee_id: str

class TaskResponse(TaskBase):
    id: str
    created_at: datetime = Field(..., alias="createdAt")
    updated_at: datetime = Field(..., alias="updatedAt")
    creator_id: Optional[str]
    team: Optional[TeamResponse] = None
    assignee: Optional[UserResponse] = None

    class Config:
        from_attributes = True
        populate_by_name = True

class TaskFilter(BaseModel):
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    assignee_id: Optional[str] = None
    team_id: Optional[str] = None
    start_date: Optional[datetime] = Field(None, alias="startDate")
    end_date: Optional[datetime] = Field(None, alias="endDate")
    search: Optional[str] = None

    class Config:
        from_attributes = True
        populate_by_name = True
