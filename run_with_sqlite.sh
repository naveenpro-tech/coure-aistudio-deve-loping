#!/bin/bash

# Run Affiliate Learning Platform with SQLite (for testing without Docker/PostgreSQL)

set -e

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Starting Affiliate Learning Platform${NC}"
echo -e "${BLUE}(SQLite Mode - Testing Only)${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Update backend .env to use SQLite
echo -e "${BLUE}Configuring SQLite database...${NC}"
cd backend

# Backup current .env
cp .env .env.postgres.backup 2>/dev/null || true

# Create SQLite .env
cat > .env << 'EOF'
# Database Configuration (SQLite)
DATABASE_URL=sqlite:///./app.db

# JWT Secret
SECRET_KEY=dev-secret-key-for-testing-minimum-32-characters-long-12345
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080

# Email Configuration (Mock)
EMAIL_FROM=noreply@affiliate-test.local
SMTP_HOST=smtp.mailtrap.io
SMTP_PORT=2525
SMTP_USER=test_user
SMTP_PASSWORD=test_password
SMTP_FROM_EMAIL=noreply@affiliate-test.local
SMTP_USE_TLS=true

# Razorpay Configuration (Test Mode)
RAZORPAY_KEY_ID=rzp_test_RVITYZydk1qCKG
RAZORPAY_KEY_SECRET=7vg4WSaIiTbmDFodp0WAdjaa

# Cloudinary Configuration (Mock)
CLOUDINARY_CLOUD_NAME=test-cloud
CLOUDINARY_API_KEY=123456789012345
CLOUDINARY_API_SECRET=test-secret-key

# AI Services (Mock)
OPENAI_API_KEY=sk-test-mock-key
HUGGINGFACE_API_KEY=hf_test_mock_key
GEMINI_API_KEY=test_gemini_key

# Application Settings
APP_NAME=Affiliate Learning Platform
FRONTEND_URL=http://localhost:3000
BACKEND_URL=http://localhost:8000
API_BASE_URL=http://localhost:8000
ENVIRONMENT=development

# Payout Settings
PAYOUT_DAY=MONDAY
MINIMUM_PAYOUT_AMOUNT=500.0

# Studio Settings
IMAGEGEN_PROVIDER=mock
STORAGE_PROVIDER=local
EOF

echo -e "${GREEN}✅ SQLite configured${NC}\n"

# Activate venv
source venv/bin/activate

# Run migrations
echo -e "${BLUE}Running database migrations...${NC}"
alembic upgrade head

echo -e "${GREEN}✅ Database ready${NC}\n"

# Start backend in background
echo -e "${BLUE}Starting backend server...${NC}"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > ../backend.log 2>&1 &
BACKEND_PID=$!

cd ..

# Wait for backend to start
echo -e "${BLUE}Waiting for backend to start...${NC}"
sleep 5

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
npm run dev > ../frontend.log 2>&1 &
FRONTEND_PID=$!

cd ..

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}✅ All services started!${NC}"
echo -e "${GREEN}========================================${NC}\n"

echo -e "${BLUE}Access URLs:${NC}"
echo -e "  Frontend:    ${GREEN}http://localhost:3000${NC}"
echo -e "  Backend API: ${GREEN}http://localhost:8000${NC}"
echo -e "  API Docs:    ${GREEN}http://localhost:8000/docs${NC}\n"

echo -e "${BLUE}Logs:${NC}"
echo -e "  Backend:  tail -f backend.log"
echo -e "  Frontend: tail -f frontend.log\n"

echo -e "${YELLOW}Press Ctrl+C to stop all services${NC}\n"

# Cleanup function
cleanup() {
    echo -e "\n${YELLOW}Stopping services...${NC}"
    kill $BACKEND_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    echo -e "${GREEN}✅ Services stopped${NC}"
    exit 0
}

# Wait for Ctrl+C
trap cleanup INT TERM
wait

