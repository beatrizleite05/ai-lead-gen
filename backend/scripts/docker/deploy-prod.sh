#!/bin/bash

# Production deployment script for AI Lead Generation Backend
# This script sets up the production environment with Docker

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Change to project directory
cd "$PROJECT_DIR"

print_status "Starting AI Lead Generation Backend - Production Deployment"

# Check if .env file exists
if [ ! -f ".env" ]; then
    print_warning ".env file not found. Creating from template..."
    cp .env.example .env
    print_warning "Please edit .env file with your production values before continuing!"
    read -p "Press Enter to continue after editing .env file..."
fi

# Create production docker-compose override
cat > docker-compose.prod.yml << 'EOF'
version: '3.8'

services:
  backend:
    restart: always
    environment:
      - ENVIRONMENT=production
      - DEBUG=false
    command: ["gunicorn", "main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  postgres:
    restart: always
    volumes:
      - postgres_prod_data:/var/lib/postgresql/data

  redis:
    restart: always
    volumes:
      - redis_prod_data:/data

volumes:
  postgres_prod_data:
  redis_prod_data:
EOF

print_status "Building production images..."
docker-compose -f docker-compose.yml -f docker-compose.prod.yml build

print_status "Starting production services..."
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

print_status "Waiting for services to be healthy..."
sleep 10

print_status "Running database migrations..."
docker-compose -f docker-compose.yml -f docker-compose.prod.yml exec backend alembic upgrade head

print_success "Production deployment completed!"
print_status "Backend API is available at http://localhost:8000"
print_status "API Documentation: http://localhost:8000/docs"

print_status "Service status:"
docker-compose -f docker-compose.yml -f docker-compose.prod.yml ps
