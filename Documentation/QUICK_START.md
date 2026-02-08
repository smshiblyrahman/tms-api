# 🚀 Quick Start Guide

This guide will get your Task Management API up and running in 5 minutes.

## 1. Navigate to Project Directory

```bash
cd task-management-api
```

## 2. Grant Execute Permissions and Start

```bash
chmod +x start.sh
./start.sh
```

This script will:
- Build Docker images
- Start PostgreSQL and FastAPI containers
- Run database migrations
- Seed initial data (if `seed.sh` is present and executable)

## 3. Access Your API

Once the containers are running (this may take a minute or two initially):

- **API Root**: [http://localhost:8000](http://localhost:8000)
- **Interactive API Docs (Swagger UI)**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Alternative Docs (ReDoc)**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **PgAdmin (PostgreSQL UI)**: [http://localhost:8080](http://localhost:8080) (Use email `admin@example.com`, password `admin` to log in, then connect to the `api_db` server.)

## 4. Default Credentials (for initial testing)

- **Admin User (for PgAdmin login and initial API testing)**:
  - **Email**: `admin@example.com`
  - **Password**: `admin`

## 5. Next Steps

- Explore the API endpoints using the interactive documentation.
- Refer to `README.md` for complete project details.
- Refer to `API_TESTING_GUIDE.md` for detailed API testing examples.
- Refer to `IMPLEMENTATION_GUIDE.md` for a step-by-step setup in Cursor AI.
