from contextlib import asynccontextmanager
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

from app.api.v1 import auth, users, teams, tasks
from app.database import engine, Base

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create all tables (if they don't exist) before the application starts
    # In a real-world scenario with Alembic, this might be handled by migrations
    # but for initial setup, it's convenient.
    # Base.metadata.create_all(bind=engine) # Commenting out since Alembic handles migrations
    print("Starting up...")
    yield
    print("Shutting down...")

app = FastAPI(
    title="Task Management API",
    description="A comprehensive Task Management System with authentication, user, team, and task management.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS
origins = [
    "http://localhost",
    "http://localhost:3000", # Example frontend origin
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(teams.router, prefix="/api/v1/teams", tags=["Teams"])
app.include_router(tasks.router, prefix="/api/v1/tasks", tags=["Tasks"])

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
