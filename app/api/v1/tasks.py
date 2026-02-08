from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Annotated, Optional
import uuid
from datetime import datetime

from app import crud, schemas
from app.dependencies import get_db, get_current_user, get_current_manager_or_admin_user
from app.models.user import User
from app.models.task import Task, TaskStatus, TaskPriority

router = APIRouter()

@router.post("/", response_model=schemas.TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(task: schemas.TaskCreate, current_user: Annotated[User, Depends(get_current_manager_or_admin_user)], db: Session = Depends(get_db)):
    db_team = crud.get_team(db, team_id=task.team_id)
    if db_team is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
    
    new_task_id = str(uuid.uuid4())
    db_task = Task(id=new_task_id, **task.model_dump(), creator_id=current_user.id)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@router.get("/", response_model=List[schemas.TaskResponse])
def read_tasks(
    current_user: Annotated[User, Depends(get_current_user)],
    status: Optional[TaskStatus] = Query(None, description="Filter by task status"),
    priority: Optional[TaskPriority] = Query(None, description="Filter by task priority"),
    assignee_id: Optional[str] = Query(None, description="Filter by assignee ID"),
    team_id: Optional[str] = Query(None, description="Filter by team ID"),
    start_date: Optional[datetime] = Query(None, description="Filter by tasks with deadline after this date"),
    end_date: Optional[datetime] = Query(None, description="Filter by tasks with deadline before this date"),
    search: Optional[str] = Query(None, description="Search by title or description"),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    filters = schemas.TaskFilter(
        status=status,
        priority=priority,
        assignee_id=assignee_id,
        team_id=team_id,
        start_date=start_date,
        end_date=end_date,
        search=search
    )
    tasks = crud.get_tasks(db, current_user=current_user, filters=filters, skip=skip, limit=limit)
    return tasks

@router.get("/{task_id}", response_model=schemas.TaskResponse)
def read_task(task_id: str, current_user: Annotated[User, Depends(get_current_user)], db: Session = Depends(get_db)):
    db_task = crud.get_task(db, task_id=task_id)
    if db_task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    # Ensure user has access to the task (either assigned, creator, or member of the team, or admin/manager)
    has_access = (
        db_task.assignee_id == current_user.id or
        db_task.creator_id == current_user.id or
        (db_task.team and any(member.id == current_user.id for member in db_task.team.members)) or
        current_user.is_admin or
        current_user.role == "manager"
    )

    if not has_access:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions to view this task")
    
    return db_task

@router.put("/{task_id}", response_model=schemas.TaskResponse)
def update_task(task_id: str, task: schemas.TaskUpdate, current_user: Annotated[User, Depends(get_current_manager_or_admin_user)], db: Session = Depends(get_db)):
    db_task = crud.get_task(db, task_id=task_id)
    if db_task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    updated_task_data = task.model_dump(exclude_unset=True)
    for key, value in updated_task_data.items():
        setattr(db_task, key, value)
    
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@router.patch("/{task_id}/status", response_model=schemas.TaskResponse)
def update_task_status(task_id: str, status_update: schemas.TaskStatusUpdate, current_user: Annotated[User, Depends(get_current_user)], db: Session = Depends(get_db)):
    db_task = crud.get_task(db, task_id=task_id)
    if db_task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    # Only assignee, creator, or admin/manager can update task status
    if not (db_task.assignee_id == current_user.id or db_task.creator_id == current_user.id or current_user.is_admin or current_user.role == "manager"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions to update this task status")

    db_task.status = status_update.status
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@router.patch("/{task_id}/assign", response_model=schemas.TaskResponse)
def assign_task(task_id: str, assign_to: schemas.TaskAssign, current_user: Annotated[User, Depends(get_current_manager_or_admin_user)], db: Session = Depends(get_db)):
    db_task = crud.get_task(db, task_id=task_id)
    if db_task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    db_assignee = crud.get_user(db, user_id=assign_to.assignee_id)
    if db_assignee is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignee user not found")

    db_task.assignee_id = assign_to.assignee_id
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: str, current_user: Annotated[User, Depends(get_current_manager_or_admin_user)], db: Session = Depends(get_db)):
    db_task = crud.get_task(db, task_id=task_id)
    if db_task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    db.delete(db_task)
    db.commit()
    return {"message": "Task deleted successfully"}
