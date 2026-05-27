.PHONY: help install dev build up down logs clean test backend frontend ai-agent

# Default target
help:
	@echo "Aastha Hospitals - Available Commands:"
	@echo ""
	@echo "Development:"
	@echo "  make install       - Install all dependencies"
	@echo "  make dev           - Start development servers"
	@echo "  make backend       - Start backend only"
	@echo "  make frontend      - Start frontend only"
	@echo "  make ai-agent      - Start AI agent only"
	@echo ""
	@echo "Docker:"
	@echo "  make build         - Build Docker images"
	@echo "  make up            - Start all services with Docker"
	@echo "  make down          - Stop all services"
	@echo "  make logs          - View logs"
	@echo "  make restart       - Restart all services"
	@echo ""
	@echo "Database:"
	@echo "  make db-init       - Initialize database"
	@echo "  make db-migrate    - Run database migrations"
	@echo "  make db-reset      - Reset database"
	@echo ""
	@echo "Testing:"
	@echo "  make test          - Run all tests"
	@echo "  make test-backend  - Run backend tests"
	@echo "  make test-frontend - Run frontend tests"
	@echo "  make test-ai       - Run AI agent tests"
	@echo ""
	@echo "Maintenance:"
	@echo "  make clean         - Clean build artifacts"
	@echo "  make format        - Format code"
	@echo "  make lint          - Lint code"
	@echo ""

# Installation
install:
	@echo "Installing dependencies..."
	cd backend && python -m venv venv && . venv/bin/activate && pip install -r requirements.txt
	cd frontend && npm install
	@echo "Installation complete!"

# Development
dev:
	@echo "Starting development servers..."
	@make -j3 backend frontend ai-agent

backend:
	@echo "Starting backend server..."
	cd backend && . venv/bin/activate && uvicorn app.main:app --reload --port 8000

frontend:
	@echo "Starting frontend server..."
	cd frontend && npm run dev

ai-agent:
	@echo "Starting AI agent..."
	cd patient_triage_agent && docker-compose up

# Docker
build:
	@echo "Building Docker images..."
	docker-compose build

up:
	@echo "Starting services with Docker..."
	docker-compose up -d
	@echo "Services started! Access:"
	@echo "  Frontend: http://localhost:80"
	@echo "  Backend API: http://localhost:8000"
	@echo "  API Docs: http://localhost:8000/docs"
	@echo "  AI Agent: http://localhost:11434"

down:
	@echo "Stopping services..."
	docker-compose down

logs:
	docker-compose logs -f

restart:
	@make down
	@make up

# Database
db-init:
	@echo "Initializing database..."
	cd backend && . venv/bin/activate && python scripts/init_db.py

db-migrate:
	@echo "Running migrations..."
	cd backend && . venv/bin/activate && alembic upgrade head

db-reset:
	@echo "Resetting database..."
	cd backend && rm -f hospital.db && . venv/bin/activate && python scripts/init_db.py

# Testing
test:
	@make test-backend
	@make test-frontend
	@make test-ai

test-backend:
	@echo "Running backend tests..."
	cd backend && . venv/bin/activate && pytest

test-frontend:
	@echo "Running frontend tests..."
	cd frontend && npm test

test-ai:
	@echo "Running AI agent tests..."
	cd patient_triage_agent && python test_cases.py

# Maintenance
clean:
	@echo "Cleaning build artifacts..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "node_modules" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "dist" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "build" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	find . -type f -name "*.log" -delete 2>/dev/null || true
	@echo "Clean complete!"

format:
	@echo "Formatting code..."
	cd backend && . venv/bin/activate && black . && isort .
	cd frontend && npm run format

lint:
	@echo "Linting code..."
	cd backend && . venv/bin/activate && flake8 . && mypy .
	cd frontend && npm run lint

# Production
prod-build:
	@echo "Building for production..."
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml build

prod-up:
	@echo "Starting production services..."
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

prod-down:
	@echo "Stopping production services..."
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml down

# Backup
backup:
	@echo "Creating backup..."
	mkdir -p backups
	docker-compose exec postgres pg_dump -U hospital_user hospital_db > backups/backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "Backup created in backups/"

restore:
	@echo "Restoring from backup..."
	@read -p "Enter backup file name: " backup_file; \
	docker-compose exec -T postgres psql -U hospital_user hospital_db < backups/$$backup_file

# Health check
health:
	@echo "Checking service health..."
	@curl -f http://localhost:8000/health || echo "Backend: DOWN"
	@curl -f http://localhost:80/health || echo "Frontend: DOWN"
	@curl -f http://localhost:11434/api/tags || echo "AI Agent: DOWN"

# Made with Bob
