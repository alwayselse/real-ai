# Production Dockerfile for Real-AI Backend
# Python 3.11 (Azure-stable version)
# Single-stage build for faster iteration

FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Set environment variables
# Prevents Python from writing .pyc files (bytecode)
ENV PYTHONDONTWRITEBYTECODE=1
# Ensures Python output is sent straight to terminal without buffering
ENV PYTHONUNBUFFERED=1
# Azure App Service listens on port 8000
ENV PORT=8000

# Install system dependencies
# - build-essential: Compiler for Python packages with C extensions
# - libpq-dev: PostgreSQL client library for psycopg2
# - curl: For health checks
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first (Docker layer caching optimization)
# If requirements.txt doesn't change, this layer is cached
COPY requirements.txt .

# Install Python dependencies
# --no-cache-dir: Reduces image size by not storing pip cache
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user for security
# Azure App Service runs as root by default, but this is best practice
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app
USER appuser

# Make startup script executable
RUN chmod +x /app/startup.sh

# Expose port 8000 (Azure App Service default)
EXPOSE 8000

# Health check (Docker native health monitoring)
# Checks /health endpoint every 30 seconds
# Timeout after 10 seconds, start checking after 10 seconds
# Fail after 3 consecutive failures
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run startup script (Gunicorn + Uvicorn workers)
CMD ["/app/startup.sh"]
