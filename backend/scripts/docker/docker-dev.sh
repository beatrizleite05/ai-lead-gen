#!/bin/bash

# AI Lead Generation - Docker Management Script
# Usage: ./docker-dev.sh [start|stop|restart|build|logs|clean|status]

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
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

case "${1:-status}" in
    "start")
        print_status "Starting AI Lead Generation development environment..."
        docker-compose up -d
        print_success "Services started! Backend available at http://localhost:8000"
        print_status "Run './docker-dev.sh logs' to view logs"
        ;;
    
    "stop")
        print_status "Stopping AI Lead Generation services..."
        docker-compose down
        print_success "Services stopped"
        ;;
    
    "restart")
        print_status "Restarting AI Lead Generation services..."
        docker-compose down
        docker-compose up -d
        print_success "Services restarted"
        ;;
    
    "build")
        print_status "Building AI Lead Generation services..."
        docker-compose build --no-cache
        print_success "Build completed"
        ;;
    
    "rebuild")
        print_status "Rebuilding and restarting services..."
        docker-compose down
        docker-compose build --no-cache
        docker-compose up -d
        print_success "Services rebuilt and restarted"
        ;;
    
    "logs")
        print_status "Showing logs (press Ctrl+C to exit)..."
        docker-compose logs -f
        ;;
    
    "logs-backend")
        print_status "Showing backend logs (press Ctrl+C to exit)..."
        docker-compose logs -f backend
        ;;
    
    "logs-db")
        print_status "Showing database logs (press Ctrl+C to exit)..."
        docker-compose logs -f postgres
        ;;
    
    "shell")
        print_status "Opening shell in backend container..."
        docker-compose exec backend bash
        ;;
    
    "db-shell")
        print_status "Opening PostgreSQL shell..."
        docker-compose exec postgres psql -U leadgen_user -d leadgen_db
        ;;
    
    "redis-shell")
        print_status "Opening Redis shell..."
        docker-compose exec redis redis-cli
        ;;
    
    "clean")
        print_warning "This will remove all containers, volumes, and images. Are you sure? (y/N)"
        read -r response
        if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
            print_status "Cleaning up Docker resources..."
            docker-compose down -v --remove-orphans
            docker system prune -f
            print_success "Cleanup completed"
        else
            print_status "Cleanup cancelled"
        fi
        ;;
    
    "status")
        print_status "Current status of AI Lead Generation services:"
        echo ""
        docker-compose ps
        echo ""
        print_status "Container health status:"
        docker ps --filter name=ai-leadgen --filter name=leadgen --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
        ;;
    
    "migrate")
        print_status "Running database migrations..."
        docker-compose exec backend alembic upgrade head
        print_success "Migrations completed"
        ;;
    
    "test")
        print_status "Running tests in Docker container..."
        docker-compose exec backend python -m pytest tests/ -v
        ;;
    
    "help"|"-h"|"--help")
        echo "AI Lead Generation - Docker Development Helper"
        echo ""
        echo "Usage: $0 [COMMAND]"
        echo ""
        echo "Commands:"
        echo "  start          Start all services"
        echo "  stop           Stop all services"
        echo "  restart        Restart all services"
        echo "  build          Build all images"
        echo "  rebuild        Rebuild and restart all services"
        echo "  logs           Show logs for all services"
        echo "  logs-backend   Show backend logs only"
        echo "  logs-db        Show database logs only"
        echo "  shell          Open bash shell in backend container"
        echo "  db-shell       Open PostgreSQL shell"
        echo "  redis-shell    Open Redis shell"
        echo "  clean          Remove containers, volumes, and images"
        echo "  status         Show current status of services"
        echo "  migrate        Run database migrations"
        echo "  test           Run tests"
        echo "  help           Show this help message"
        ;;
    
    *)
        print_error "Unknown command: $1"
        print_status "Run '$0 help' for available commands"
        exit 1
        ;;
esac
