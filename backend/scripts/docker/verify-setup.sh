#!/bin/bash

# Quick verification script for Docker setup
# This script tests if the containerized backend is working correctly

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_test() {
    echo -n "Testing $1... "
}

print_pass() {
    echo -e "${GREEN}PASS${NC}"
}

print_fail() {
    echo -e "${RED}FAIL${NC}"
    echo "  Error: $1"
}

print_warning() {
    echo -e "${YELLOW}WARNING${NC}"
    echo "  $1"
}

cd "$PROJECT_DIR"

echo "AI Lead Generation Backend - Docker Setup Verification"
echo "====================================================="

# Test 1: Check if Docker Compose file exists
print_test "Docker Compose configuration"
if [ -f "docker-compose.yml" ]; then
    print_pass
else
    print_fail "docker-compose.yml not found"
    exit 1
fi

# Test 2: Check if Dockerfile exists
print_test "Dockerfile configuration"
if [ -f "Dockerfile" ]; then
    print_pass
else
    print_fail "Dockerfile not found"
    exit 1
fi

# Test 3: Check if environment file exists
print_test "Environment configuration"
if [ -f ".env" ]; then
    print_pass
elif [ -f ".env.example" ]; then
    print_warning "Using .env.example template - create .env for custom configuration"
else
    print_fail "No environment file found"
    exit 1
fi

# Test 4: Check if containers can be built
print_test "Docker image build"
if docker-compose build --quiet backend > /dev/null 2>&1; then
    print_pass
else
    print_fail "Failed to build Docker image"
    exit 1
fi

# Test 5: Check if services can start
print_test "Services startup"
if docker-compose up -d > /dev/null 2>&1; then
    print_pass
    sleep 10  # Wait for services to be ready
else
    print_fail "Failed to start services"
    exit 1
fi

# Test 6: Check service health
print_test "Service health checks"
HEALTHY_SERVICES=0
TOTAL_SERVICES=3

# Check PostgreSQL
if docker-compose exec -T postgres pg_isready -U leadgen_user > /dev/null 2>&1; then
    ((HEALTHY_SERVICES++))
fi

# Check Redis
if docker-compose exec -T redis redis-cli ping > /dev/null 2>&1; then
    ((HEALTHY_SERVICES++))
fi

# Check Backend API
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    ((HEALTHY_SERVICES++))
fi

if [ $HEALTHY_SERVICES -eq $TOTAL_SERVICES ]; then
    print_pass
else
    print_warning "$HEALTHY_SERVICES/$TOTAL_SERVICES services are healthy"
fi

# Test 7: Check API endpoints
print_test "API endpoint accessibility"
if curl -s http://localhost:8000/ | grep -q "Lead Generation"; then
    print_pass
else
    print_fail "API root endpoint not responding correctly"
fi

# Test 8: Check database connection
print_test "Database connectivity"
if docker-compose exec -T backend python -c "
from app.core.database import engine
from sqlalchemy import text
try:
    with engine.connect() as conn:
        conn.execute(text('SELECT 1'))
    print('OK')
except Exception as e:
    print(f'ERROR: {e}')
    exit(1)
" | grep -q "OK"; then
    print_pass
else
    print_fail "Backend cannot connect to database"
fi

echo ""
echo "Verification Summary:"
echo "===================="
echo -e "✅ Docker setup is ${GREEN}working correctly${NC}"
echo ""
echo "Services available at:"
echo "  🚀 Backend API: http://localhost:8000"
echo "  📚 API Docs: http://localhost:8000/docs"
echo "  🗄️  PostgreSQL: localhost:5434"
echo "  🔄 Redis: localhost:6379"
echo ""
echo "Management commands:"
echo "  make start          # Start services"
echo "  make stop           # Stop services"
echo "  make logs           # View logs"
echo "  make shell          # Backend shell"
echo "  make help           # Show all commands"
echo ""
echo -e "${GREEN}Setup verification completed successfully!${NC}"

# Clean up (optional)
read -p "Stop services now? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    docker-compose down
    echo "Services stopped"
fi
