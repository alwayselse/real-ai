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

# Run database migrations for cost tracking (v1.4) and session memory (v1.11)
echo "🔄 Running database migrations..."
python -c "
from sqlalchemy import create_engine, text
from app.core.config import settings
import sys

try:
    engine = create_engine(settings.DATABASE_URL)
    with engine.connect() as conn:
        # Add cost tracking columns if they don't exist (v1.4)
        conn.execute(text('ALTER TABLE conversation_logs ADD COLUMN IF NOT EXISTS input_tokens INTEGER;'))
        conn.execute(text('ALTER TABLE conversation_logs ADD COLUMN IF NOT EXISTS output_tokens INTEGER;'))
        conn.execute(text('ALTER TABLE conversation_logs ADD COLUMN IF NOT EXISTS total_tokens INTEGER;'))
        conn.execute(text('ALTER TABLE conversation_logs ADD COLUMN IF NOT EXISTS estimated_cost_usd DOUBLE PRECISION;'))
        
        # Add session memory columns (v1.11)
        conn.execute(text('ALTER TABLE conversation_logs ADD COLUMN IF NOT EXISTS turn_number INTEGER;'))
        conn.commit()
    print('✅ Migrations completed')
except Exception as e:
    print(f'⚠️  Migration warning: {e}')
    # Don't fail startup on migration errors
" || echo "⚠️  Migrations skipped"

# Run session memory migration script (v1.11)
echo "🔄 Running session memory migration..."
python migrate_session_memory.py || echo "⚠️  Session migration skipped (may already exist)"

# Run projects migration script (v1.12)
echo "🔄 Running projects migration..."
python migrate_projects.py || echo "⚠️  Projects migration skipped (may already exist)"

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
