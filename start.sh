#!/bin/bash

# Exit immediately if a command exits with a non-zero status.
set -e

# Check if .env file exists, if not, copy from .env.example
if [ ! -f .env ]; then
  echo "Creating .env from .env.example"
  cp .env.example .env
fi

echo "Building and starting Docker containers..."
docker-compose up -d --build

echo "Checking database health..."
# Wait for the database to be healthy
until docker-compose exec db pg_isready -U $(grep POSTGRES_USER .env | cut -d '=' -f2) -d $(grep POSTGRES_DB .env | cut -d '=' -f2);
do
  echo "Waiting for database to be ready..."
  sleep 2
done
echo "Database is healthy."

echo "Running Alembic migrations..."
docker-compose exec api alembic upgrade head

echo "Application started. Access it at http://localhost:8000"
echo "Interactive Docs at http://localhost:8000/docs"
echo "PgAdmin at http://localhost:8080"
