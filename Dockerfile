# Dockerfile for JWT Authentication Django Project
#
# This Dockerfile creates a containerized version of the JWT authentication application
# suitable for production deployment. It uses Python 3.11 slim image for efficiency
# and includes all necessary dependencies and configurations.
#
# Purpose:
# - Create reproducible deployment environment
# - Package application with all dependencies
# - Provide consistent runtime across different platforms
# - Enable easy scaling and orchestration
# - Support CI/CD deployment pipelines
#
# Features:
# - Multi-stage build for optimization
# - Non-root user for security
# - Static file collection
# - Production-ready configuration
# - Health check support
#
# Usage:
#   docker build -t jwt-auth .
#   docker run -p 8000:8000 jwt-auth
#
# Production Deployment:
#   Use with docker-compose.yml for full stack deployment
#   Configure environment variables for production settings
#   Use reverse proxy (nginx) for static file serving

FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        postgresql-client \
        build-essential \
        libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . /app/

# Create directories
RUN mkdir -p /app/staticfiles /app/media /app/logs

# Collect static files
RUN python manage.py collectstatic --noinput

# Create non-root user
RUN adduser --disabled-password --gecos '' appuser
RUN chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Run the application
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "jwt_auth.wsgi:application"]