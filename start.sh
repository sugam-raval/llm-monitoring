#!/bin/bash

# LLM Monitoring System - Quick Start Script

set -e  # Exit on error

echo "🚀 Starting LLM Monitoring System..."
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if .env exists
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  .env file not found. Copying from .env.example...${NC}"
    cp .env.example .env
    echo -e "${RED}❌ Please edit .env file with your actual database credentials before continuing!${NC}"
    exit 1
fi

# Start Backend
echo -e "${GREEN}📦 Starting Backend (FastAPI)...${NC}"
cd backend

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo -e "${RED}❌ UV package manager not found!${NC}"
    echo "Please install UV: curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

# Install dependencies if needed
if [ ! -d ".venv" ]; then
    echo "Installing backend dependencies..."
    uv sync || uv pip install fastapi uvicorn asyncpg pydantic pydantic-settings python-dotenv pandas
fi

# Start backend in background
echo "Starting FastAPI server on port 8000..."
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
echo -e "${GREEN}✅ Backend started (PID: $BACKEND_PID)${NC}"

# Wait for backend to be ready
sleep 3

# Start Frontend
echo ""
echo -e "${GREEN}🎨 Starting Frontend (Next.js)...${NC}"
cd ../frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "Installing frontend dependencies..."
    npm install
fi

# Start frontend
echo "Starting Next.js dev server on port 3000..."
npm run dev &
FRONTEND_PID=$!
echo -e "${GREEN}✅ Frontend started (PID: $FRONTEND_PID)${NC}"

# Print access URLs
echo ""
echo -e "${GREEN}════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}✨ LLM Monitoring System is running!${NC}"
echo -e "${GREEN}════════════════════════════════════════════════════════${NC}"
echo ""
echo -e "📊 Dashboard:   ${YELLOW}http://localhost:3000${NC}"
echo -e "📡 API:         ${YELLOW}http://localhost:8000${NC}"
echo -e "📖 API Docs:    ${YELLOW}http://localhost:8000/docs${NC}"
echo ""
echo -e "${GREEN}Press Ctrl+C to stop all services${NC}"
echo ""

# Wait for Ctrl+C
trap "echo ''; echo 'Stopping services...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT

# Keep script running
wait
