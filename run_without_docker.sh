#!/bin/bash

# Run Affiliate Learning Platform without Docker
# Uses local PostgreSQL installation

set -e

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Starting Affiliate Learning Platform${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    echo -e "${YELLOW}PostgreSQL not found. Installing...${NC}"
    sudo apt-get update
    sudo apt-get install -y postgresql postgresql-contrib
fi

# Start PostgreSQL service
echo -e "${BLUE}Starting PostgreSQL service...${NC}"
sudo service postgresql start

# Create database and user
echo -e "${BLUE}Setting up database...${NC}"
sudo -u postgres psql -c "CREATE USER affiliate_user WITH PASSWORD 'affiliate_secure_password_2024';" 2>/dev/null || echo "User exists"
sudo -u postgres psql -c "CREATE DATABASE affiliate_db OWNER affiliate_user;" 2>/dev/null || echo "Database exists"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE affiliate_db TO affiliate_user;" 2>/dev/null

echo -e "${GREEN}✅ PostgreSQL ready${NC}\n"

# Backend setup
echo -e "${BLUE}Setting up backend...${NC}"
cd backend

# Activate venv
source venv/bin/activate

# Run migrations
echo -e "${BLUE}Running database migrations...${NC}"
alembic upgrade head

echo -e "${GREEN}✅ Backend ready${NC}\n"

# Start backend in background
echo -e "${BLUE}Starting backend server...${NC}"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

cd ..

# Frontend setup
echo -e "${BLUE}Setting up frontend...${NC}"
cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo -e "${BLUE}Installing frontend dependencies...${NC}"
    npm install
fi

echo -e "${GREEN}✅ Frontend ready${NC}\n"

# Start frontend
echo -e "${BLUE}Starting frontend server...${NC}"
npm run dev &
FRONTEND_PID=$!

cd ..

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}✅ All services started!${NC}"
echo -e "${GREEN}========================================${NC}\n"

echo -e "${BLUE}Access URLs:${NC}"
echo -e "  Frontend:    ${GREEN}http://localhost:3000${NC}"
echo -e "  Backend API: ${GREEN}http://localhost:8000${NC}"
echo -e "  API Docs:    ${GREEN}http://localhost:8000/docs${NC}\n"

echo -e "${YELLOW}Press Ctrl+C to stop all services${NC}\n"

# Wait for Ctrl+C
trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait

