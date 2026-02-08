from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Annotated
import uuid

from app import crud, schemas
from app.dependencies import get_db, get_current_manager_or_admin_user, get_current_user
from app.models.user import User
from app.models.team import Team, TeamMember

router = APIRouter()

@router.post("/", response_model=schemas.TeamResponse, status_code=status.HTTP_201_CREATED)
def create_team(team: schemas.TeamCreate, current_user: Annotated[User, Depends(get_current_manager_or_admin_user)], db: Session = Depends(get_db)):
    new_team_id = str(uuid.uuid4())
    db_team = Team(id=new_team_id, **team.model_dump(), creator_id=current_user.id)
    db.add(db_team)
    db.commit()
    db.refresh(db_team)
    return db_team

@router.get("/", response_model=List[schemas.TeamResponse])
def read_teams(current_user: Annotated[User, Depends(get_current_user)], skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    teams = crud.get_teams(db, skip=skip, limit=limit)
    return teams

@router.get("/{team_id}", response_model=schemas.TeamResponse)
def read_team(team_id: str, current_user: Annotated[User, Depends(get_current_user)], db: Session = Depends(get_db)):
    db_team = crud.get_team(db, team_id=team_id)
    if db_team is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
    
    # Check if the current user is a member of the team or an admin/manager
    if not (current_user.is_admin or current_user.role == "manager" or any(member.id == current_user.id for member in db_team.members)):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions to view this team")
        
    return db_team

@router.put("/{team_id}", response_model=schemas.TeamResponse)
def update_team(team_id: str, team: schemas.TeamUpdate, current_user: Annotated[User, Depends(get_current_manager_or_admin_user)], db: Session = Depends(get_db)):
    db_team = crud.get_team(db, team_id=team_id)
    if db_team is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
    
    updated_team_data = team.model_dump(exclude_unset=True)
    for key, value in updated_team_data.items():
        setattr(db_team, key, value)
    
    db.add(db_team)
    db.commit()
    db.refresh(db_team)
    return db_team

@router.delete("/{team_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_team(team_id: str, current_user: Annotated[User, Depends(get_current_manager_or_admin_user)], db: Session = Depends(get_db)):
    db_team = crud.get_team(db, team_id=team_id)
    if db_team is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
    
    db.delete(db_team)
    db.commit()
    return {"message": "Team deleted successfully"}

@router.post("/{team_id}/members", response_model=schemas.TeamResponse)
def add_team_member(team_id: str, member: schemas.TeamMemberAdd, current_user: Annotated[User, Depends(get_current_manager_or_admin_user)], db: Session = Depends(get_db)):
    db_team = crud.get_team(db, team_id=team_id)
    if db_team is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
    
    db_user = crud.get_user(db, user_id=member.user_id)
    if db_user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    if db_user in db_team.members:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User is already a member of this team")
    
    db_team.members.append(db_user)
    db.commit()
    db.refresh(db_team)
    return db_team

@router.delete("/{team_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_team_member(team_id: str, user_id: str, current_user: Annotated[User, Depends(get_current_manager_or_admin_user)], db: Session = Depends(get_db)):
    db_team = crud.get_team(db, team_id=team_id)
    if db_team is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
    
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    if db_user not in db_team.members:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User is not a member of this team")
    
    db_team.members.remove(db_user)
    db.commit()
    db.refresh(db_team)
    return {"message": "User removed from team successfully"}
