from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User, UserRole

def test_read_users_as_admin(client: TestClient, admin_token: str, db_session: Session):
    response = client.get(
        "/api/v1/users/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 3  # Admin, Manager, Member seeded users
    assert any(user["email"] == "admin@test.com" for user in data)

def test_read_users_as_manager(client: TestClient, manager_token: str, db_session: Session):
    response = client.get(
        "/api/v1/users/",
        headers={
            "Authorization": f"Bearer {manager_token}"
        }
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Not enough permissions"

def test_read_user_as_admin(client: TestClient, admin_token: str, get_member_user: User):
    response = client.get(
        f"/api/v1/users/{get_member_user.id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "member@test.com"

def test_read_non_existent_user_as_admin(client: TestClient, admin_token: str):
    response = client.get(
        f"/api/v1/users/non_existent_id",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"

def test_update_user_as_admin(client: TestClient, admin_token: str, get_member_user: User):
    response = client.put(
        f"/api/v1/users/{get_member_user.id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "full_name": "Updated Member Name",
            "role": "manager"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Updated Member Name"
    assert data["role"] == UserRole.manager.value

def test_update_user_as_manager(client: TestClient, manager_token: str, get_member_user: User):
    response = client.put(
        f"/api/v1/users/{get_member_user.id}",
        headers={
            "Authorization": f"Bearer {manager_token}"
        },
        json={
            "full_name": "Updated Member Name",
            "role": "member"
        }
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Not enough permissions"

def test_delete_user_as_admin(client: TestClient, admin_token: str, get_member_user: User, db_session: Session):
    user_id_to_delete = get_member_user.id
    response = client.delete(
        f"/api/v1/users/{user_id_to_delete}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    assert response.status_code == 204
    
    # Verify user is deleted from DB
    deleted_user = db_session.query(User).filter(User.id == user_id_to_delete).first()
    assert deleted_user is None

def test_delete_user_as_member(client: TestClient, member_token: str, get_manager_user: User):
    response = client.delete(
        f"/api/v1/users/{get_manager_user.id}",
        headers={
            "Authorization": f"Bearer {member_token}"
        }
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Not enough permissions"
