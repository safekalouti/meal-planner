# =============================================================================
# Dockerfile for Meal Planner
# =============================================================================
# This file tells Docker how to build a "container" - think of it as a
# lightweight virtual computer that has everything your app needs to run.
#
# When Fly.io deploys your app, it:
# 1. Reads this file
# 2. Builds a container image following these instructions
# 3. Runs that container on their servers
# =============================================================================

# -----------------------------------------------------------------------------
# Step 1: Start with a base image
# -----------------------------------------------------------------------------
# We use Python 3.11 "slim" - a minimal version that's smaller and faster.
# "slim" means it only has what's needed to run Python, nothing extra.
FROM python:3.11-slim

# -----------------------------------------------------------------------------
# Step 2: Set up the working directory
# -----------------------------------------------------------------------------
# This creates a folder called /app inside the container and makes it the
# "current directory" for all following commands.
WORKDIR /app

# -----------------------------------------------------------------------------
# Step 3: Install system dependencies
# -----------------------------------------------------------------------------
# Some Python packages need additional system tools to install properly.
# We install them, then clean up to keep the image small.
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# -----------------------------------------------------------------------------
# Step 4: Copy and install Python dependencies
# -----------------------------------------------------------------------------
# We copy requirements.txt first (before the rest of the code) because Docker
# caches each step. If requirements.txt hasn't changed, Docker skips
# reinstalling packages, making builds much faster.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# -----------------------------------------------------------------------------
# Step 5: Copy the rest of the application code
# -----------------------------------------------------------------------------
# Now we copy everything else. The .dockerignore file tells Docker which
# files to skip (like .git, __pycache__, etc.)
COPY . .

# -----------------------------------------------------------------------------
# Step 6: Create a directory for the database
# -----------------------------------------------------------------------------
# We'll store SQLite database in /data, which we'll mount as a persistent
# volume in Fly.io so data survives restarts and deployments.
RUN mkdir -p /data

# -----------------------------------------------------------------------------
# Step 7: Set environment variables
# -----------------------------------------------------------------------------
# PYTHONUNBUFFERED=1: Makes Python print output immediately (better for logs)
# PYTHONDONTWRITEBYTECODE=1: Prevents Python from creating .pyc files
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# -----------------------------------------------------------------------------
# Step 8: Expose the port
# -----------------------------------------------------------------------------
# This documents which port the app listens on. Fly.io uses 8080 internally.
EXPOSE 8080

# -----------------------------------------------------------------------------
# Step 9: Run the application
# -----------------------------------------------------------------------------
# gunicorn is a production-grade server for Python web apps.
# - "app:app" means: from app.py, use the 'app' variable (our Flask app)
# - "--bind 0.0.0.0:8080" means: listen on all network interfaces, port 8080
# - "--workers 2" means: run 2 worker processes to handle requests
# - "--timeout 120" means: allow requests up to 120 seconds before timing out
CMD ["gunicorn", "app:app", "--bind", "0.0.0.0:8080", "--workers", "2", "--timeout", "120"]
