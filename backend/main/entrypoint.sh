#!/bin/sh
set -e

echo "Waiting for Postgres..."
until pg_isready -h $POSTGRES_HOST -d $POSTGRES_DB; do
  sleep 5
done

echo "Postgres is up. Running migrations..."
alembic -c main/alembic.ini upgrade head

echo "Starting API..."
exec uvicorn main.main:app --host 0.0.0.0 --port 8000