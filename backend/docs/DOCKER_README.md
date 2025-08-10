# Docker Setup for AI Lead Generation Backend

This document provides comprehensive instructions for running the AI Lead Generation backend using Docker.

## Quick Start

### Prerequisites
- Docker (version 20.10+)
- Docker Compose (version 2.0+)

### Development Setup

1. **Clone and navigate to the backend directory**
   ```bash
   cd backend
   ```

2. **Run the migration script (if you have existing containers)**
   ```bash
   ./scripts/docker/migrate-containers.sh
   ```

3. **Or start fresh with Docker Compose**
   ```bash
   docker-compose up -d
   ```

4. **Use the helper script for easier management**
   ```bash
   ./scripts/docker/docker-dev.sh start
   ```

## Available Services

- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **PostgreSQL**: localhost:5434
- **Redis**: localhost:6379

## Docker Compose Services

### PostgreSQL Database (`ai-leadgen-postgres`)
- **Image**: postgres:15
- **Port**: 5434:5432
- **Database**: leadgen_db
- **Username**: leadgen_user
- **Password**: leadgen_password

### Redis Cache (`leadgen-redis`)
- **Image**: redis:7-alpine
- **Port**: 6379:6379

### Backend API (`ai-leadgen-backend`)
- **Build**: From local Dockerfile
- **Port**: 8000:8000
- **Environment**: Development (with hot reload)

## Management Scripts

### Development Script (`./scripts/docker/docker-dev.sh`)

```bash
# Start all services
./scripts/docker/docker-dev.sh start

# Stop all services
./scripts/docker/docker-dev.sh stop

# Restart all services
./scripts/docker/docker-dev.sh restart

# Build images
./scripts/docker/docker-dev.sh build

# View logs
./scripts/docker/docker-dev.sh logs

# Open backend shell
./scripts/docker/docker-dev.sh shell

# Open database shell
./scripts/docker/docker-dev.sh db-shell

# Check service status
./scripts/docker/docker-dev.sh status

# Run database migrations
./scripts/docker/docker-dev.sh migrate

# Clean up everything
./scripts/docker/docker-dev.sh clean

# Show help
./scripts/docker/docker-dev.sh help
```

### Production Deployment (`./scripts/docker/deploy-prod.sh`)

```bash
# Deploy to production
./scripts/docker/deploy-prod.sh
```

### Migration Script (`./scripts/docker/migrate-containers.sh`)

```bash
# Migrate from existing standalone containers
./scripts/docker/migrate-containers.sh
```

## Environment Configuration

### Development Environment
Copy `.env.example` to `.env` and modify as needed:

```bash
cp .env.example .env
```

The `.env.example` file contains all necessary configuration options for both Docker and local development, including:

- **LinkedIn API credentials** for social media integration
- **Database and Redis URLs** (with Docker and local variants)
- **AI service API keys** (OpenAI, ScraperAPI)
- **Email verification services** (Hunter.io, ZeroBounce)
- **Rate limiting settings** for LinkedIn API
- **Application settings** and CORS configuration

### Key Environment Variables

```env
# LinkedIn API Configuration
LINKEDIN_CLIENT_ID=your_linkedin_client_id_here
LINKEDIN_CLIENT_SECRET=your_linkedin_client_secret_here
LINKEDIN_REDIRECT_URI=http://localhost:8000/auth/linkedin/callback

# Database (Docker configuration)
DATABASE_URL=postgresql://leadgen_user:leadgen_password@postgres:5432/leadgen_db

# Redis (Docker configuration)
REDIS_URL=redis://redis:6379/0

# JWT
SECRET_KEY=your-super-secret-jwt-key-change-this-in-production

# AI Services
OPENAI_API_KEY=your-openai-api-key-here
SCRAPERAPI_KEY=your-scraperapi-key-here

# Email Verification (optional)
HUNTER_API_KEY=your_hunter_io_api_key_here
ZEROBOUNCE_API_KEY=your_zerobounce_api_key_here

# Application Settings
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO

# Rate Limiting
LINKEDIN_RATE_LIMIT_PER_MINUTE=30
LINKEDIN_RATE_LIMIT_PER_HOUR=500
LINKEDIN_RATE_LIMIT_PER_DAY=5000
```

## Common Commands

### Docker Compose Commands

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# Build and start
docker-compose up --build -d

# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend

# Execute commands in containers
docker-compose exec backend bash
docker-compose exec postgres psql -U leadgen_user -d leadgen_db
docker-compose exec redis redis-cli

# Scale services (if needed)
docker-compose up -d --scale backend=3
```

### Database Operations

```bash
# Run migrations
docker-compose exec backend alembic upgrade head

# Create new migration
docker-compose exec backend alembic revision --autogenerate -m "description"

# Reset database
docker-compose down -v
docker-compose up -d
```

## Troubleshooting

### Common Issues

1. **Port conflicts**
   - Check if ports 5434, 6379, or 8000 are already in use
   - Modify ports in `docker-compose.yml` if needed

2. **Permission issues**
   - Ensure scripts are executable: `chmod +x scripts/docker/*.sh`

3. **Database connection issues**
   - Wait for PostgreSQL to be fully ready (health check)
   - Check logs: `docker-compose logs postgres`

4. **Container not starting**
   - Check logs: `docker-compose logs [service-name]`
   - Verify environment variables in `.env`

### Health Checks

All services include health checks:

```bash
# Check service health
docker-compose ps

# Manual health check
curl http://localhost:8000/health
```

### Data Persistence

Data is persisted in Docker volumes:
- `postgres_data`: PostgreSQL data
- `redis_data`: Redis data

### Backup and Restore

```bash
# Backup PostgreSQL
docker-compose exec postgres pg_dump -U leadgen_user leadgen_db > backup.sql

# Restore PostgreSQL
docker-compose exec -T postgres psql -U leadgen_user -d leadgen_db < backup.sql

# Backup Redis
docker-compose exec redis redis-cli BGSAVE
docker cp leadgen-redis:/data/dump.rdb ./redis_backup.rdb
```

## Production Considerations

### Security
- Change default passwords in production
- Use strong JWT secret keys
- Configure proper CORS origins
- Use environment-specific `.env` files

### Performance
- Use Gunicorn with multiple workers (handled in production setup)
- Configure proper resource limits
- Set up monitoring and logging

### Deployment
```bash
# Production deployment
./scripts/docker/deploy-prod.sh

# Or manually with production compose file
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

## Development Workflow

1. **Start development environment**
   ```bash
   ./scripts/docker/docker-dev.sh start
   ```

2. **Make code changes** (hot reload enabled)

3. **View logs for debugging**
   ```bash
   ./scripts/docker/docker-dev.sh logs-backend
   ```

4. **Run tests**
   ```bash
   ./scripts/docker/docker-dev.sh shell
   pytest tests/
   ```

5. **Database migrations**
   ```bash
   ./scripts/docker/docker-dev.sh migrate
   ```

## Integration with IDEs

### VS Code
- Use the Remote-Containers extension
- Attach to the running backend container for development

### PyCharm
- Configure Docker interpreter
- Set up remote debugging if needed

## Monitoring

### Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend

# Follow with timestamps
docker-compose logs -f -t
```

### Resource Usage
```bash
# Container stats
docker stats

# System usage
docker system df
```

This Docker setup provides a complete development and production environment for the AI Lead Generation backend, with easy management scripts and comprehensive configuration options.
