#!/bin/bash

# Migration script to move from existing containers to Docker Compose setup
# This script will help preserve your data during the transition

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

cd "$PROJECT_DIR"

print_status "AI Lead Generation - Container Migration Script"
print_warning "This script will help migrate from existing containers to Docker Compose"

# Check for existing containers
print_status "Checking for existing containers..."

if docker ps -a --format '{{.Names}}' | grep -q "ai-leadgen-postgres"; then
    print_status "Found existing PostgreSQL container: ai-leadgen-postgres"
    POSTGRES_EXISTS=true
else
    print_status "No existing PostgreSQL container found"
    POSTGRES_EXISTS=false
fi

if docker ps -a --format '{{.Names}}' | grep -q "leadgen-redis"; then
    print_status "Found existing Redis container: leadgen-redis"
    REDIS_EXISTS=true
else
    print_status "No existing Redis container found"
    REDIS_EXISTS=false
fi

if [ "$POSTGRES_EXISTS" = true ] || [ "$REDIS_EXISTS" = true ]; then
    echo ""
    print_warning "Existing containers detected. Migration options:"
    echo "1. Stop and remove existing containers (data will be preserved in Docker volumes)"
    echo "2. Keep existing containers running (may cause port conflicts)"
    echo "3. Backup data from existing containers first"
    echo ""
    read -p "Choose option (1/2/3): " choice
    
    case $choice in
        1)
            print_status "Stopping and removing existing containers..."
            
            if [ "$POSTGRES_EXISTS" = true ]; then
                print_status "Stopping ai-leadgen-postgres..."
                docker stop ai-leadgen-postgres || true
                docker rm ai-leadgen-postgres || true
            fi
            
            if [ "$REDIS_EXISTS" = true ]; then
                print_status "Stopping leadgen-redis..."
                docker stop leadgen-redis || true
                docker rm leadgen-redis || true
            fi
            
            print_success "Existing containers removed"
            ;;
        2)
            print_warning "Keeping existing containers. You may need to adjust ports in docker-compose.yml"
            ;;
        3)
            print_status "Creating backup directory..."
            mkdir -p ./backups/$(date +%Y%m%d_%H%M%S)
            BACKUP_DIR="./backups/$(date +%Y%m%d_%H%M%S)"
            
            if [ "$POSTGRES_EXISTS" = true ]; then
                print_status "Starting PostgreSQL container for backup..."
                docker start ai-leadgen-postgres || true
                sleep 5
                
                print_status "Creating PostgreSQL backup..."
                docker exec ai-leadgen-postgres pg_dump -U leadgen_user leadgen_db > "$BACKUP_DIR/postgres_backup.sql"
                print_success "PostgreSQL backup saved to $BACKUP_DIR/postgres_backup.sql"
                
                docker stop ai-leadgen-postgres
            fi
            
            if [ "$REDIS_EXISTS" = true ]; then
                print_status "Starting Redis container for backup..."
                docker start leadgen-redis || true
                sleep 3
                
                print_status "Creating Redis backup..."
                docker exec leadgen-redis redis-cli BGSAVE
                sleep 2
                docker cp leadgen-redis:/data/dump.rdb "$BACKUP_DIR/redis_backup.rdb"
                print_success "Redis backup saved to $BACKUP_DIR/redis_backup.rdb"
                
                docker stop leadgen-redis
            fi
            
            print_success "Backups completed in $BACKUP_DIR"
            
            print_status "Now removing existing containers..."
            docker rm ai-leadgen-postgres || true
            docker rm leadgen-redis || true
            ;;
        *)
            print_error "Invalid option selected"
            exit 1
            ;;
    esac
fi

print_status "Setting up new Docker Compose environment..."

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    print_status "Creating .env file from template..."
    cp .env.example .env
    print_warning "Please review and update the .env file with your actual values"
fi

print_status "Building Docker images..."
docker-compose build

print_status "Starting services with Docker Compose..."
docker-compose up -d

print_status "Waiting for services to be ready..."
sleep 15

print_status "Running database migrations..."
docker-compose exec backend alembic upgrade head || print_warning "Migration failed - you may need to run this manually"

print_success "Migration completed!"
print_status "Your new Docker Compose setup is ready:"
echo ""
docker-compose ps
echo ""
print_status "Useful commands:"
echo "  Start services:    docker-compose up -d"
echo "  Stop services:     docker-compose down"
echo "  View logs:         docker-compose logs -f"
echo "  Backend shell:     docker-compose exec backend bash"
echo "  Database shell:    docker-compose exec postgres psql -U leadgen_user -d leadgen_db"
echo ""
print_status "Or use the helper script: ./scripts/docker/docker-dev.sh [command]"
