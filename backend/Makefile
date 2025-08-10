# AI Lead Generation Backend - Docker Management
# Run 'make help' to see available commands

.PHONY: help start stop restart build logs shell db-shell clean status migrate test

# Default target
.DEFAULT_GOAL := help

help: ## Show this help message
	@echo "AI Lead Generation Backend - Docker Commands"
	@echo ""
	@awk 'BEGIN {FS = ":.*##"} /^[a-zA-Z_-]+:.*##/ { printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2 }' $(MAKEFILE_LIST)

start: ## Start all services
	@./scripts/docker/docker-dev.sh start

stop: ## Stop all services
	@./scripts/docker/docker-dev.sh stop

restart: ## Restart all services
	@./scripts/docker/docker-dev.sh restart

build: ## Build all images
	@./scripts/docker/docker-dev.sh build

rebuild: ## Rebuild and restart all services
	@./scripts/docker/docker-dev.sh rebuild

logs: ## Show logs for all services
	@./scripts/docker/docker-dev.sh logs

logs-backend: ## Show backend logs only
	@./scripts/docker/docker-dev.sh logs-backend

logs-db: ## Show database logs only
	@./scripts/docker/docker-dev.sh logs-db

shell: ## Open shell in backend container
	@./scripts/docker/docker-dev.sh shell

db-shell: ## Open PostgreSQL shell
	@./scripts/docker/docker-dev.sh db-shell

redis-shell: ## Open Redis shell
	@./scripts/docker/docker-dev.sh redis-shell

clean: ## Clean up all Docker resources
	@./scripts/docker/docker-dev.sh clean

status: ## Show status of all services
	@./scripts/docker/docker-dev.sh status

migrate: ## Run database migrations
	@./scripts/docker/docker-dev.sh migrate

test: ## Run tests in Docker container
	@./scripts/docker/docker-dev.sh test

migrate-containers: ## Migrate from existing containers
	@./scripts/docker/migrate-containers.sh

deploy-prod: ## Deploy to production
	@./scripts/docker/deploy-prod.sh

# Quick development workflow
dev: start ## Start development environment and show logs
	@echo "Development environment started!"
	@echo "Backend API: http://localhost:8000"
	@echo "API Docs: http://localhost:8000/docs"
	@echo ""
	@echo "Press Ctrl+C to stop following logs..."
	@./scripts/docker/docker-dev.sh logs

# Setup for first time
setup: ## Initial setup (copy env file and start services)
	@echo "Setting up AI Lead Generation Backend..."
	@if [ ! -f .env ]; then cp .env.example .env; echo "Created .env file - please update with your values"; fi
	@./scripts/docker/docker-dev.sh build
	@./scripts/docker/docker-dev.sh start
	@./scripts/docker/docker-dev.sh migrate
	@echo "Setup complete! Backend available at http://localhost:8000"
