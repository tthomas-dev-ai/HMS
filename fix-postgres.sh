#!/bin/bash

# PostgreSQL Troubleshooting and Fix Script
# This script helps diagnose and fix PostgreSQL startup issues

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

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

echo ""
echo "=========================================="
echo "  PostgreSQL Troubleshooting"
echo "=========================================="
echo ""

# Step 1: Stop all containers
print_status "Step 1: Stopping all containers..."
docker-compose down
print_success "Containers stopped"

# Step 2: Remove volumes (clean slate)
print_warning "Step 2: Removing old volumes (this will delete data)..."
docker volume rm hms_postgres_data 2>/dev/null || true
print_success "Volumes removed"

# Step 3: Check if port 5432 is available
print_status "Step 3: Checking if port 5432 is available..."
if lsof -Pi :5432 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    print_error "Port 5432 is in use!"
    print_status "Processes using port 5432:"
    lsof -Pi :5432 -sTCP:LISTEN
    echo ""
    read -p "Kill these processes? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        lsof -ti:5432 | xargs kill -9
        print_success "Processes killed"
    else
        print_error "Please free port 5432 manually and try again"
        exit 1
    fi
else
    print_success "Port 5432 is available"
fi

# Step 4: Create .env if missing
if [ ! -f .env ]; then
    print_status "Step 4: Creating .env file..."
    cat > .env << 'EOF'
# Database Configuration
POSTGRES_DB=hospital_db
POSTGRES_USER=hospital_user
POSTGRES_PASSWORD=hospital_pass

# Backend Configuration
SECRET_KEY=change-this-to-a-secure-secret-key-min-32-chars-long
SESSION_EXPIRE_HOURS=24
LOG_LEVEL=INFO

# CORS Origins
CORS_ORIGINS=http://localhost:5173,http://localhost:80,http://localhost:3000

# API URL for Frontend
VITE_API_URL=http://localhost:8000
EOF
    print_success ".env file created"
else
    print_success "Step 4: .env file exists"
fi

# Step 5: Start PostgreSQL only
print_status "Step 5: Starting PostgreSQL..."
docker-compose up -d postgres

# Step 6: Wait and check
print_status "Step 6: Waiting for PostgreSQL to start (30 seconds)..."
sleep 5

for i in {1..25}; do
    if docker-compose exec -T postgres pg_isready -U hospital_user -d hospital_db >/dev/null 2>&1; then
        print_success "PostgreSQL is ready!"
        
        # Show container status
        echo ""
        print_status "Container status:"
        docker-compose ps postgres
        
        # Show logs
        echo ""
        print_status "Recent logs:"
        docker-compose logs --tail=20 postgres
        
        echo ""
        print_success "PostgreSQL is working correctly!"
        echo ""
        print_status "You can now start other services:"
        echo "  docker-compose up -d"
        echo ""
        exit 0
    fi
    echo -n "."
    sleep 1
done

# If we get here, PostgreSQL failed
echo ""
print_error "PostgreSQL failed to start after 30 seconds"
echo ""
print_status "Container status:"
docker-compose ps postgres
echo ""
print_status "Full logs:"
docker-compose logs postgres
echo ""
print_error "Please check the logs above for errors"
exit 1

# Made with Bob
