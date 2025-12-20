#!/bin/bash

# GenAI FinVest - Professional Investment Platform Startup Script
# This script starts both backend and frontend services

echo "🚀 Starting GenAI FinVest - Professional Investment Platform"
echo "============================================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}⚠️ Virtual environment not found. Creating one...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
echo -e "${BLUE}📦 Activating virtual environment...${NC}"
source venv/bin/activate

# Install/update dependencies
echo -e "${BLUE}� Installing dependencies...${NC}"
pip install -r requirements.txt

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️ .env file not found. Copying from .env.example...${NC}"
    cp .env.example .env
    echo -e "${YELLOW}⚠️ Please edit .env file with your API keys before proceeding${NC}"
    read -p "Press Enter to continue after editing .env file..."
fi

# Create logs directory if it doesn't exist
mkdir -p logs

# Function to check if port is in use
check_port() {
    local port=$1
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        return 0  # Port is in use
    else
        return 1  # Port is free
    fi
}

# Check backend port
if check_port 8000; then
    echo -e "${YELLOW}⚠️ Port 8000 is already in use. Backend might already be running.${NC}"
else
    echo -e "${GREEN}✅ Port 8000 is available${NC}"
fi

# Check frontend port
if check_port 8501; then
    echo -e "${YELLOW}⚠️ Port 8501 is already in use. Frontend might already be running.${NC}"
else
    echo -e "${GREEN}✅ Port 8501 is available${NC}"
fi

# Start backend in background
echo -e "${BLUE}🔧 Starting FastAPI backend server...${NC}"
cd backend
nohup uvicorn main:app --host 0.0.0.0 --port 8000 --reload > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
echo -e "${GREEN}✅ Backend started (PID: $BACKEND_PID)${NC}"
cd ..

# Wait for backend to start
echo -e "${BLUE}⏳ Waiting for backend to initialize...${NC}"
sleep 5

# Check if backend is running
if curl -f http://localhost:8000/api/health >/dev/null 2>&1; then
    echo -e "${GREEN}✅ Backend health check passed${NC}"
else
    echo -e "${YELLOW}⚠️ Backend health check failed (this is normal for first startup)${NC}"
fi

# Start frontend
echo -e "${BLUE}🎨 Starting Streamlit frontend...${NC}"
cd frontend
echo -e "${GREEN}✅ Frontend starting on http://localhost:8501${NC}"

# Cleanup function
cleanup() {
    echo -e "\n${YELLOW}🛑 Shutting down services...${NC}"
    kill $BACKEND_PID 2>/dev/null
    echo -e "${GREEN}✅ Services stopped${NC}"
    exit 0
}

# Set trap to cleanup on script exit
trap cleanup SIGINT SIGTERM

echo -e "${BLUE}📊 GenAI FinVest is now running!${NC}"
echo -e "${GREEN}Frontend: http://localhost:8501${NC}"
echo -e "${GREEN}Backend API: http://localhost:8000${NC}"
echo -e "${GREEN}API Docs: http://localhost:8000/api/docs${NC}"
echo -e "${YELLOW}Press Ctrl+C to stop all services${NC}"

streamlit run app.py --server.port 8501 --server.address 0.0.0.0

# Start frontend
echo "🎨 Starting frontend..."
cd frontend
streamlit run app.py --server.port 8501 --server.address 0.0.0.0 &
FRONTEND_PID=$!
cd ..

echo "✅ GenAI FinVest is running!"
echo "📊 Frontend: http://localhost:8501"
echo "🔧 Backend API: http://localhost:8000"
echo "📖 API Docs: http://localhost:8000/docs"

# Function to cleanup on exit
cleanup() {
    echo "🛑 Shutting down GenAI FinVest..."
    kill $BACKEND_PID $FRONTEND_PID 2>/dev/null
    exit
}

# Trap cleanup on script termination
trap cleanup SIGINT SIGTERM

# Wait for processes
wait