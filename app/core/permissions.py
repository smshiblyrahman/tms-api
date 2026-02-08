from fastapi import HTTPException, status
from app.models.user import User, UserRole

def check_admin_permission(current_user: User):
    if not current_user.is_admin and current_user.role != UserRole.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only administrators can perform this action.")

def check_manager_or_admin_permission(current_user: User):
    if not (current_user.is_admin or current_user.role == UserRole.admin or current_user.role == UserRole.manager):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only managers or administrators can perform this action.")
