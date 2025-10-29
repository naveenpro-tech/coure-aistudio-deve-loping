#!/bin/bash

# PostgreSQL Setup Script for Affiliate Learning Platform
# This script automates the complete setup process

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
print_header() {
    echo -e "\n${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}\n"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Check prerequisites
check_prerequisites() {
    print_header "Checking Prerequisites"
    
    # Check Docker
    if command -v docker &> /dev/null; then
        print_success "Docker is installed: $(docker --version)"
    else
        print_error "Docker is not installed. Please install Docker Desktop."
        exit 1
    fi
    
    # Check Docker Compose (both standalone and plugin)
    if command -v docker-compose &> /dev/null; then
        print_success "Docker Compose is installed: $(docker-compose --version)"
    elif docker compose version &> /dev/null; then
        print_success "Docker Compose (plugin) is installed: $(docker compose version)"
        # Create alias for docker-compose
        alias docker-compose='docker compose'
    else
        print_error "Docker Compose is not installed."
        exit 1
    fi
    
    # Check Python
    if command -v python3 &> /dev/null; then
        print_success "Python is installed: $(python3 --version)"
    else
        print_error "Python 3 is not installed."
        exit 1
    fi
    
    # Check Node.js
    if command -v node &> /dev/null; then
        print_success "Node.js is installed: $(node --version)"
    else
        print_error "Node.js is not installed."
        exit 1
    fi
}

# Start PostgreSQL
start_postgres() {
    print_header "Starting PostgreSQL"

    print_info "Starting PostgreSQL container..."
    docker compose -f docker-compose.postgres.yml up -d postgres 2>/dev/null || docker-compose -f docker-compose.postgres.yml up -d postgres
    
    print_info "Waiting for PostgreSQL to be ready..."
    sleep 10
    
    # Check if PostgreSQL is ready
    if docker exec affiliate_postgres pg_isready -U affiliate_user > /dev/null 2>&1; then
        print_success "PostgreSQL is ready!"
    else
        print_error "PostgreSQL failed to start. Check logs with: docker-compose -f docker-compose.postgres.yml logs postgres"
        exit 1
    fi
}

# Setup environment
setup_environment() {
    print_header "Setting Up Environment"
    
    if [ ! -f "backend/.env" ]; then
        if [ -f "backend/.env.example" ]; then
            print_info "Creating backend/.env from template..."
            cp backend/.env.example backend/.env
            print_success "Created backend/.env"
            print_warning "Please edit backend/.env with your credentials before continuing!"
            print_info "Press Enter when ready..."
            read
        else
            print_error "backend/.env.example not found!"
            exit 1
        fi
    else
        print_success "backend/.env already exists"
    fi
}

# Install backend dependencies
install_backend_deps() {
    print_header "Installing Backend Dependencies"
    
    cd backend
    
    if [ ! -d "venv" ]; then
        print_info "Creating Python virtual environment..."
        python3 -m venv venv
    fi
    
    print_info "Activating virtual environment..."
    source venv/bin/activate
    
    print_info "Installing Python packages..."
    pip install -r requirements.txt
    
    print_success "Backend dependencies installed"
    
    cd ..
}

# Run database migrations
run_migrations() {
    print_header "Running Database Migrations"
    
    cd backend
    source venv/bin/activate
    
    print_info "Running Alembic migrations..."
    alembic upgrade head
    
    print_success "Database migrations complete"
    
    cd ..
}

# Create admin user
create_admin() {
    print_header "Creating Admin User"
    
    cd backend
    source venv/bin/activate
    
    if [ -f "create_admin_user.py" ]; then
        print_info "Running admin user creation script..."
        python create_admin_user.py
        print_success "Admin user created"
    else
        print_warning "create_admin_user.py not found - skipping admin creation"
    fi
    
    cd ..
}

# Install frontend dependencies
install_frontend_deps() {
    print_header "Installing Frontend Dependencies"
    
    cd frontend
    
    print_info "Installing npm packages..."
    npm install
    
    print_success "Frontend dependencies installed"
    
    cd ..
}

# Start all services
start_services() {
    print_header "Starting All Services"

    print_info "Starting backend, frontend, and pgAdmin..."
    docker compose -f docker-compose.postgres.yml up -d 2>/dev/null || docker-compose -f docker-compose.postgres.yml up -d

    print_success "All services started!"
}

# Display access information
display_info() {
    print_header "Setup Complete! 🎉"
    
    echo -e "${GREEN}Your Affiliate Learning Platform is ready!${NC}\n"
    
    echo -e "${BLUE}Access URLs:${NC}"
    echo -e "  Frontend:    ${GREEN}http://localhost:3000${NC}"
    echo -e "  Backend API: ${GREEN}http://localhost:8000${NC}"
    echo -e "  API Docs:    ${GREEN}http://localhost:8000/docs${NC}"
    echo -e "  pgAdmin:     ${GREEN}http://localhost:5050${NC}"
    echo -e "               Email: admin@affiliate.local"
    echo -e "               Password: admin123\n"
    
    echo -e "${BLUE}Useful Commands:${NC}"
    echo -e "  View logs:        ${YELLOW}docker-compose -f docker-compose.postgres.yml logs -f${NC}"
    echo -e "  Stop services:    ${YELLOW}docker-compose -f docker-compose.postgres.yml down${NC}"
    echo -e "  Restart services: ${YELLOW}docker-compose -f docker-compose.postgres.yml restart${NC}"
    echo -e "  Database shell:   ${YELLOW}docker exec -it affiliate_postgres psql -U affiliate_user -d affiliate_db${NC}\n"
    
    echo -e "${BLUE}Next Steps:${NC}"
    echo -e "  1. Open ${GREEN}http://localhost:3000${NC} in your browser"
    echo -e "  2. Register a new user account"
    echo -e "  3. Login with admin credentials to access admin panel"
    echo -e "  4. Start creating courses and packages!\n"
}

# Main execution
main() {
    print_header "Affiliate Learning Platform - PostgreSQL Setup"
    
    check_prerequisites
    start_postgres
    setup_environment
    install_backend_deps
    run_migrations
    create_admin
    install_frontend_deps
    start_services
    display_info
}

# Run main function
main

