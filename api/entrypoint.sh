#!/bin/bash
set -e

echo "Starting Content Factory API Entrypoint..."

# Wait for DB to be ready
echo "Waiting for database (db:5432)..."
for i in {1..10}; do
  if python3 -c "import socket; s = socket.socket(); s.connect(('db', 5432))" 2>/dev/null; then
    echo "Database is reachable!"
    break
  fi
  echo "Database not reachable. Retrying in 2 seconds ($i/10)..."
  sleep 2
done

# Run migrations
echo "Running Alembic migrations..."
if alembic upgrade head; then
  echo "Migrations successful!"
else
  echo "Migrations FAILED! Check traceback below:"
  alembic upgrade head
  exit 1
fi

# Start Server
echo "Starting Uvicorn server..."
exec uvicorn main:app --host 0.0.0.0 --port 8000 --reload
