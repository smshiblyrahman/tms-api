#!/bin/bash

# Wait for PostgreSQL to be ready
until pg_isready -h db -p 5432 -U ${POSTGRES_USER} -d ${POSTGRES_DB};
do
  echo "Waiting for PostgreSQL to be ready..."
  sleep 2
done

echo "PostgreSQL is ready. Running migrations..."

# Run Alembic migrations
alembic upgrade head

echo "Migrations complete. Starting FastAPI application..."

# Start FastAPI application
uvicorn app.main:app --host 0.0.0.0 --port 8000
