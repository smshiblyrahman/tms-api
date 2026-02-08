from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models.user import UserRole

def test_register_user(client: TestClient, db_session: Session):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@example.com",
            "password": "password123",
            "full_name": "Test User"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "id" in data
    assert data["role"] == UserRole.member.value

def test_register_existing_user(client: TestClient, db_session: Session):
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "exist@example.com",
            "password": "password123",
            "full_name": "Existing User"
        }
    )
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "exist@example.com",
            "password": "password123",
            "full_name": "Existing User"
        }
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"

def test_login_for_access_token(client: TestClient, db_session: Session):
    # A user is already seeded by conftest: admin@test.com / testadmin
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@test.com",
            "password": "testadmin"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_invalid_credentials(client: TestClient, db_session: Session):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@test.com",
            "password": "wrongpassword"
        }
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"

def test_read_users_me(client: TestClient, admin_token: str):
    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "admin@test.com"
    assert data["full_name"] == "Test Admin"
    assert data["role"] == UserRole.admin.value

def test_read_users_me_unauthorized(client: TestClient):
    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": "Bearer invalid_token"
        }
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Could not validate credentials"
