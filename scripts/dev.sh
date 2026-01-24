#!/bin/bash

# Development server starter script
# Starts all services concurrently for local development

echo "🚀 Starting Ankio Development Environment..."

# Check if required tools are installed
command -v node >/dev/null 2>&1 || { echo "❌ Node.js is required but not installed. Aborting." >&2; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "❌ Python 3 is required but not installed. Aborting." >&2; exit 1; }

# Function to kill all background processes on exit
cleanup() {
    echo "🛑 Stopping all services..."
    kill $(jobs -p) 2>/dev/null
    exit
}

trap cleanup EXIT INT TERM

# Start Frontend (Next.js)
echo "📦 Starting Next.js frontend..."
cd frontend && npm run dev &
FRONTEND_PID=$!

# Start Backend (FastAPI)
echo "🔧 Starting FastAPI backend..."
cd backend && uvicorn app.main:app --reload --port 8000 &
BACKEND_PID=$!

# Start Convex (if configured)
if [ -f "convex.json" ]; then
    echo "🔄 Starting Convex..."
    npx convex dev &
    CONVEX_PID=$!
fi

echo "✅ All services started!"
echo "📱 Frontend: http://localhost:3000"
echo "🔌 Backend: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for all background processes
wait