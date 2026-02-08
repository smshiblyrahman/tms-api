import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db as original_get_db
from app.dependencies import get_db, get_current_user
from app.models.user import User, UserRole
from app.core.security import get_password_hash
import os
import uuid

# Use a different database URL for testing
SQLALCHEMY_DATABASE_URL = os.getenv("TEST_DATABASE_URL", "sqlite:///./test.db")

engine = create_engine(SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)  # Create tables
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    # Seed data (optional)
    admin_user = User(
        id=str(uuid.uuid4()),
        email="admin@test.com",
        hashed_password=get_password_hash("testadmin"),
        full_name="Test Admin",
        is_admin=True,
        role=UserRole.admin
    )
    session.add(admin_user)
    session.commit()
    session.refresh(admin_user)

    manager_user = User(
        id=str(uuid.uuid4()),
        email="manager@test.com",
        hashed_password=get_password_hash("testmanager"),
        full_name="Test Manager",
        is_admin=False,
        role=UserRole.manager
    )
    session.add(manager_user)
    session.commit()
    session.refresh(manager_user)

    member_user = User(
        id=str(uuid.uuid4()),
        email="member@test.com",
        hashed_password=get_password_hash("testmember"),
        full_name="Test Member",
        is_admin=False,
        role=UserRole.member
    )
    session.add(member_user)
    session.commit()
    session.refresh(member_user)

    yield session

    session.close()
    transaction.rollback()  # Rollback everything after the test
    connection.close()
    Base.metadata.drop_all(bind=engine)  # Drop tables

@pytest.fixture(scope="function")
def client(db_session: TestingSessionLocal):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[original_get_db] = override_get_db
    app.dependency_overrides[get_db] = override_get_db # Override both if get_db is imported directly elsewhere
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides = {} # Clear overrides

@pytest.fixture(scope="function")
def admin_token(client: TestClient, db_session: TestingSessionLocal):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@test.com",
            "password": "testadmin"
        }
    )
    return response.json()["access_token"]

@pytest.fixture(scope="function")
def manager_token(client: TestClient, db_session: TestingSessionLocal):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "manager@test.com",
            "password": "testmanager"
        }
    )
    return response.json()["access_token"]

@pytest.fixture(scope="function")
def member_token(client: TestClient, db_session: TestingSessionLocal):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "member@test.com",
            "password": "testmember"
        }
    )
    return response.json()["access_token"]

@pytest.fixture(scope="function")
def get_admin_user(db_session: TestingSessionLocal) -> User:
    return db_session.query(User).filter(User.email == "admin@test.com").first()

@pytest.fixture(scope="function")
def get_manager_user(db_session: TestingSessionLocal) -> User:
    return db_session.query(User).filter(User.email == "manager@test.com").first()

@pytest.fixture(scope="function")
def get_member_user(db_session: TestingSessionLocal) -> User:
    return db_session.query(User).filter(User.email == "member@test.com").first()
