#!/bin/bash

# Aastha Hospitals - Complete System Startup Script
# This script ensures all services start in the correct order with proper health checks

set -e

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

# Function to check if a service is healthy
check_service_health() {
    local service_name=$1
    local max_attempts=30
    local attempt=1
    
    print_status "Checking health of $service_name..."
    
    while [ $attempt -le $max_attempts ]; do
        if docker-compose ps | grep "$service_name" | grep -q "Up (healthy)"; then
            print_success "$service_name is healthy!"
            return 0
        fi
        
        if docker-compose ps | grep "$service_name" | grep -q "Exit"; then
            print_error "$service_name has exited!"
            docker-compose logs --tail=50 "$service_name"
            return 1
        fi
        
        echo -n "."
        sleep 2
        attempt=$((attempt + 1))
    done
    
    print_warning "$service_name is not healthy yet (timeout after ${max_attempts} attempts)"
    return 1
}

# Function to wait for a service to be ready
wait_for_service() {
    local service_name=$1
    local url=$2
    local max_attempts=30
    local attempt=1
    
    print_status "Waiting for $service_name to be ready at $url..."
    
    while [ $attempt -le $max_attempts ]; do
        if curl -f -s "$url" > /dev/null 2>&1; then
            print_success "$service_name is ready!"
            return 0
        fi
        
        echo -n "."
        sleep 2
        attempt=$((attempt + 1))
    done
    
    print_error "$service_name is not responding at $url"
    return 1
}

# Main startup sequence
main() {
    echo ""
    echo "=========================================="
    echo "  Aastha Hospitals System Startup"
    echo "=========================================="
    echo ""
    
    # Check if Docker is running
    print_status "Checking Docker..."
    if ! docker info > /dev/null 2>&1; then
        print_error "Docker is not running. Please start Docker Desktop and try again."
        exit 1
    fi
    print_success "Docker is running"
    
    # Check if .env file exists
    if [ ! -f .env ]; then
        print_warning ".env file not found. Creating from .env.example..."
        if [ -f .env.example ]; then
            cp .env.example .env
            print_success "Created .env file. Please review and update if needed."
        else
            print_error ".env.example not found. Please create .env file manually."
            exit 1
        fi
    fi
    
    # Stop any existing containers
    print_status "Stopping any existing containers..."
    docker-compose down > /dev/null 2>&1 || true
    
    # Start PostgreSQL first
    echo ""
    print_status "Step 1/5: Starting PostgreSQL database..."
    docker-compose up -d postgres
    
    if check_service_health "hospital_postgres"; then
        print_success "PostgreSQL is ready"
    else
        print_error "PostgreSQL failed to start"
        exit 1
    fi
    
    # Start AI Agent (takes time to download model)
    echo ""
    print_status "Step 2/5: Starting AI Triage Agent (this may take 5-10 minutes on first run)..."
    docker-compose up -d ai-agent
    
    print_status "AI Agent is downloading Llama 3.2 model (if not cached)..."
    print_status "This is a one-time download. Subsequent starts will be faster."
    
    # Wait for AI agent with longer timeout
    sleep 10
    
    # Start Backend
    echo ""
    print_status "Step 3/5: Starting Backend API..."
    docker-compose up -d backend
    
    print_status "Backend is initializing database and starting server..."
    sleep 15
    
    if wait_for_service "Backend API" "http://localhost:8000/api/health"; then
        print_success "Backend API is ready"
    else
        print_warning "Backend API health check failed, but continuing..."
        print_status "You can check logs with: docker-compose logs backend"
    fi
    
    # Start Frontend
    echo ""
    print_status "Step 4/5: Starting Frontend..."
    docker-compose up -d frontend
    
    sleep 5
    
    if wait_for_service "Frontend" "http://localhost:80"; then
        print_success "Frontend is ready"
    else
        print_warning "Frontend health check failed, but continuing..."
    fi
    
    # Final status check
    echo ""
    print_status "Step 5/5: Verifying all services..."
    echo ""
    docker-compose ps
    
    # Print access information
    echo ""
    echo "=========================================="
    echo "  System Status"
    echo "=========================================="
    echo ""
    
    # Check each service
    if docker-compose ps | grep "hospital_postgres" | grep -q "Up"; then
        print_success "✓ PostgreSQL Database: Running"
    else
        print_error "✗ PostgreSQL Database: Not Running"
    fi
    
    if docker-compose ps | grep "hospital_ai_agent" | grep -q "Up"; then
        print_success "✓ AI Triage Agent: Running"
    else
        print_warning "✗ AI Triage Agent: Not Running (may still be downloading model)"
    fi
    
    if docker-compose ps | grep "hospital_backend" | grep -q "Up"; then
        print_success "✓ Backend API: Running"
    else
        print_error "✗ Backend API: Not Running"
    fi
    
    if docker-compose ps | grep "hospital_frontend" | grep -q "Up"; then
        print_success "✓ Frontend: Running"
    else
        print_error "✗ Frontend: Not Running"
    fi
    
    echo ""
    echo "=========================================="
    echo "  Access Information"
    echo "=========================================="
    echo ""
    echo "Frontend:        http://localhost:80"
    echo "Backend API:     http://localhost:8000"
    echo "API Docs:        http://localhost:8000/docs"
    echo "AI Agent:        http://localhost:11434"
    echo ""
    echo "=========================================="
    echo "  Test Credentials"
    echo "=========================================="
    echo ""
    echo "Nurse:  nurse@aastha.com / nurse123"
    echo "Doctor: doctor@aastha.com / doctor123"
    echo "Admin:  admin@aastha.com / admin123"
    echo "Staff:  staff@aastha.com / staff123"
    echo ""
    echo "=========================================="
    echo "  Useful Commands"
    echo "=========================================="
    echo ""
    echo "View logs:       docker-compose logs -f [service]"
    echo "Stop system:     docker-compose down"
    echo "Restart service: docker-compose restart [service]"
    echo "Check status:    docker-compose ps"
    echo ""
    
    print_success "System startup complete!"
    echo ""
    print_status "Opening browser to http://localhost:80 in 3 seconds..."
    sleep 3
    
    # Try to open browser (works on most systems)
    if command -v xdg-open > /dev/null; then
        xdg-open http://localhost:80
    elif command -v open > /dev/null; then
        open http://localhost:80
    elif command -v start > /dev/null; then
        start http://localhost:80
    else
        print_status "Please open http://localhost:80 in your browser"
    fi
}

# Run main function
main

# Made with Bob
