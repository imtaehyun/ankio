#!/bin/bash

# Build script for production deployment

echo "🏗️  Building Ankio for production..."

# Build Frontend
echo "📦 Building Next.js frontend..."
cd frontend
npm run build
if [ $? -ne 0 ]; then
    echo "❌ Frontend build failed"
    exit 1
fi
cd ..

# Build Backend (Python doesn't need build, but we can prepare)
echo "🔧 Preparing FastAPI backend..."
cd backend
# Generate requirements.txt if using poetry/pipenv
if [ -f "pyproject.toml" ]; then
    echo "📋 Generating requirements.txt from pyproject.toml..."
    pip-compile pyproject.toml -o requirements.txt 2>/dev/null || echo "Using existing requirements.txt"
fi
cd ..

# Build Docker images if Dockerfiles exist
if [ -f "docker/frontend.Dockerfile" ]; then
    echo "🐳 Building Frontend Docker image..."
    docker build -f docker/frontend.Dockerfile -t ankio-frontend:latest .
fi

if [ -f "docker/backend.Dockerfile" ]; then
    echo "🐳 Building Backend Docker image..."
    docker build -f docker/backend.Dockerfile -t ankio-backend:latest .
fi

echo "✅ Build completed successfully!"
echo "📦 Frontend build: frontend/.next"
echo "🚀 Ready for deployment"