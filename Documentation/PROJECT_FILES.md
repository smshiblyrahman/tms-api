# 📁 Project Files Overview: Task Management System

This document outlines the complete file structure and the purpose of each file and directory within the Task Management API project.

```
task-management-api/
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── entrypoint.sh
├── start.sh
├── requirements.txt
├── alembic.ini
├── alembic/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/    # Generated migration scripts
├── app/
│   ├── __init__.py
│   ├── main.py        # FastAPI application entry point
│   ├── database.py    # Database session and engine setup
│   ├── dependencies.py # Dependency injection for common utilities (DB, auth)
│   ├── models/        
│   │   ├── __init__.py
│   │   ├── user.py    # User model
│   │   ├── team.py    # Team model
│   │   └── task.py    # Task model
│   ├── schemas/       
│   │   ├── __init__.py
│   │   ├── user.py    # Pydantic schemas for User
│   │   ├── team.py    # Pydantic schemas for Team
│   │   └── task.py    # Pydantic schemas for Task
│   ├── api/v1/        
│   │   ├── __init__.py
│   │   ├── auth.py    # Authentication routes
│   │   ├── users.py   # User management routes
│   │   ├── teams.py   # Team management routes
│   │   └── tasks.py   # Task management routes
│   ├── core/          
│   │   ├── __init__.py
│   │   ├── security.py # JWT token creation, password hashing
│   │   └── permissions.py # Role-based access control logic
│   ├── tests/         
│   │   ├── __init__.py
│   │   ├── conftest.py  # Pytest fixtures
│   │   ├── test_auth.py  # Authentication tests
│   │   ├── test_users.py # User management tests
│   │   ├── test_teams.py # Team management tests
│   │   └── test_tasks.py # Task management tests
└── Documentation/
    ├── QUICK_START.md
    ├── README.md
    ├── IMPLEMENTATION_GUIDE.md
    ├── CURSOR_GUIDE.md
    ├── API_TESTING_GUIDE.md
    └── PROJECT_FILES.md (You are here!)
```

---

## 📝 File and Directory Explanations

### Root Directory (`task-management-api/`)

- **`.env.example`**: Example environment variables file. Copy to `.env` and configure.
- **`.gitignore`**: Specifies intentionally untracked files to ignore by Git.
- **`Dockerfile`**: Defines the Docker image for the FastAPI application.
- **`docker-compose.yml`**: Defines multi-container Docker application (FastAPI, PostgreSQL, PgAdmin).
- **`entrypoint.sh`**: Script executed when the FastAPI container starts, handling migrations and server startup.
- **`start.sh`**: Convenience script to build, start, and initialize the Dockerized application.
- **`requirements.txt`**: Lists Python dependencies for the project.
- **`alembic.ini`**: Configuration file for Alembic (database migration tool).

### `alembic/`

- **`env.py`**: Environment setup for Alembic migrations, integrating with SQLAlchemy models.
- **`script.py.mako`**: Template for new migration scripts.
- **`versions/`**: Directory where Alembic stores generated migration script files.

### `app/`

- **`__init__.py`**: Makes `app` a Python package.
- **`main.py`**: The main FastAPI application instance, including route definitions and event handlers.
- **`database.py`**: Contains SQLAlchemy engine, session factory, and base class for models.
- **`dependencies.py`**: Defines dependency injection functions, e.g., `get_db` for database sessions, `get_current_user` for authentication.

#### `app/models/`

- **`__init__.py`**: Imports all models to be registered with SQLAlchemy Base.
- **`user.py`**: SQLAlchemy model for the `User` table.
- **`team.py`**: SQLAlchemy model for the `Team` table.
- **`task.py`**: SQLAlchemy model for the `Task` table.

#### `app/schemas/`

- **`__init__.py`**: Imports all Pydantic schemas.
- **`user.py`**: Pydantic schemas for `User` creation, update, and response.
- **`team.py`**: Pydantic schemas for `Team` creation, update, and response.
- **`task.py`**: Pydantic schemas for `Task` creation, update, filtering, and response.

#### `app/api/v1/`

- **`__init__.py`**: Imports and registers API routers into `main.py`.
- **`auth.py`**: API endpoints for user registration, login, and current user retrieval.
- **`users.py`**: API endpoints for managing users (admin-only).
- **`teams.py`**: API endpoints for creating, listing, and managing team members.
- **`tasks.py`**: API endpoints for CRUD operations on tasks, status updates, and assignment.

#### `app/core/`

- **`__init__.py`**: Makes `core` a Python package.
- **`security.py`**: Functions for password hashing (bcrypt), JWT token encoding/decoding, and token validation.
- **`permissions.py`**: Logic for role-based access control (RBAC).

#### `app/tests/`

- **`__init__.py`**: Makes `tests` a Python package.
- **`conftest.py`**: Pytest fixtures for setting up test databases, clients, and authenticated users.
- **`test_auth.py`**: Tests for authentication endpoints.
- **`test_users.py`**: Tests for user management endpoints.
- **`test_teams.py`**: Tests for team management endpoints.
- **`test_tasks.py`**: Tests for task management endpoints.

### `Documentation/`

- Contains all the guides and project overview documents you are currently reading.

This comprehensive overview should help you navigate and understand the Task Management API codebase effectively.
