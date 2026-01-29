#!/bin/bash
# Startup script for Real-AI Backend
# Runs Gunicorn with Uvicorn workers for async FastAPI support

set -e  # Exit immediately if a command exits with non-zero status

echo "🚀 Starting Real-AI Backend..."

# Print environment info for debugging (without exposing secrets)
echo "📍 Python version: $(python --version)"
echo "📍 Working directory: $(pwd)"
echo "📍 Port: ${PORT:-8000}"

# Database connection check (optional, prevents startup if DB is unreachable)
# Uncomment if you want strict DB validation before starting server
# echo "🔍 Checking database connection..."
# python -c "from app.db.session import engine; engine.connect()" || {
#     echo "❌ Database connection failed!"
#     exit 1
# }

# Run database migrations (if using Alembic)
# Uncomment when you set up Alembic migrations
# echo "🔄 Running database migrations..."
# alembic upgrade head

echo "✅ Starting Gunicorn with Uvicorn workers..."

# Gunicorn configuration:
# - app.main:app: Import path to FastAPI app instance
# - --workers 2: Number of worker processes (2 for B1 tier, adjust for higher tiers)
# - --worker-class uvicorn.workers.UvicornWorker: Async worker for FastAPI
# - --bind 0.0.0.0:${PORT}: Listen on all interfaces, port from environment
# - --timeout 120: Worker timeout (120 seconds for LLM operations)
# - --access-logfile -: Log requests to stdout (Azure captures this)
# - --error-logfile -: Log errors to stdout
# - --log-level info: Logging verbosity
# - --preload: Load app before forking workers (saves memory)

exec gunicorn app.main:app \
    --workers 2 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:${PORT:-8000} \
    --timeout 120 \
    --access-logfile - \
    --error-logfile - \
    --log-level info \
    --preload
