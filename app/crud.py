from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from sqlalchemy import or_, and_

from app.models.user import User, UserRole
from app.models.team import Team, TeamMember
from app.models.task import Task
from app.schemas import UserCreate, TeamCreate, TaskCreate, TaskFilter

# --- User CRUD Operations ---

def get_user(db: Session, user_id: str):
    return db.query(User).filter(User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(User).offset(skip).limit(limit).all()

# --- Team CRUD Operations ---

def get_team(db: Session, team_id: str):
    return db.query(Team).filter(Team.id == team_id).first()

def get_teams(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Team).offset(skip).limit(limit).all()

# --- Task CRUD Operations ---

def get_task(db: Session, task_id: str):
    return db.query(Task).filter(Task.id == task_id).first()

def get_tasks(
    db: Session,
    current_user: User,
    filters: TaskFilter,
    skip: int = 0,
    limit: int = 100
) -> List[Task]:
    query = db.query(Task)

    # Apply filters
    if filters.status:
        query = query.filter(Task.status == filters.status)
    if filters.priority:
        query = query.filter(Task.priority == filters.priority)
    if filters.assignee_id:
        query = query.filter(Task.assignee_id == filters.assignee_id)
    if filters.team_id:
        query = query.filter(Task.team_id == filters.team_id)
    if filters.start_date:
        query = query.filter(Task.deadline >= filters.start_date)
    if filters.end_date:
        query = query.filter(Task.deadline <= filters.end_date)
    if filters.search:
        search_pattern = f"%{filters.search}%"
        query = query.filter(or_(
            Task.title.ilike(search_pattern),
            Task.description.ilike(search_pattern)
        ))

    # Enforce permissions based on user role and team membership
    if current_user.role == UserRole.member:
        # Members can only see tasks they created, are assigned to, or belong to their teams
        member_team_ids = [tm.team_id for tm in current_user.team_memberships]
        query = query.filter(or_(
            Task.creator_id == current_user.id,
            Task.assignee_id == current_user.id,
            Task.team_id.in_(member_team_ids)
        ))
    elif current_user.role == UserRole.manager:
        # Managers can see tasks they created, are assigned to, or belong to their teams
        # Plus, any tasks in teams they manage (if such a concept is introduced, for now same as member scope for simplicity)
        # For now, let's assume managers have broader visibility within their managed teams.
        # If a manager belongs to a team, they can see all tasks in that team.
        manager_team_ids = [tm.team_id for tm in current_user.team_memberships]
        query = query.filter(or_(
            Task.creator_id == current_user.id,
            Task.assignee_id == current_user.id,
            Task.team_id.in_(manager_team_ids)
        ))
    # Admins have full access, no further filtering needed for them

    query = query.offset(skip).limit(limit)
    return query.all()
