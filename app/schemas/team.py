from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.schemas.user import UserResponse

class TeamBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=500)

class TeamCreate(TeamBase):
    pass

class TeamUpdate(TeamBase):
    name: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=500)

class TeamMemberAdd(BaseModel):
    user_id: str

class TeamResponse(TeamBase):
    id: str
    creator_id: Optional[str]
    created_at: datetime = Field(..., alias="createdAt")
    updated_at: datetime = Field(..., alias="updatedAt")
    # members: List[UserResponse] = [] # This would create a circular dependency. Handle separately if needed.

    class Config:
        from_attributes = True
        populate_by_name = True

