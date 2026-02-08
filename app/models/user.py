from sqlalchemy import Column, Integer, String, Boolean, Enum
from sqlalchemy.orm import relationship
from app.database import Base
import enum

class UserRole(str, enum.Enum):
    admin = "admin"
    manager = "manager"
    member = "member"

class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False) # Deprecate, use role instead
    role = Column(Enum(UserRole), default=UserRole.member, nullable=False)

    # Relationships
    created_teams = relationship("Team", back_populates="creator", foreign_keys="[Team.creator_id]")
    team_memberships = relationship("TeamMember", back_populates="user")
    assigned_tasks = relationship("Task", back_populates="assignee")

    def __repr__(self):
        return f"<User(id='{self.id}', email='{self.email}')>"
