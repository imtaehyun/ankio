#!/bin/bash

# =============================================================================
# Ankio Deployment Script
# =============================================================================
# This script handles deployment to different environments (dev, staging, prod)
# Supports both local and CI/CD deployment scenarios
#
# Usage:
#   ./scripts/deploy.sh [environment] [service]
#
# Examples:
#   ./scripts/deploy.sh development all
#   ./scripts/deploy.sh production backend
#   ./scripts/deploy.sh staging frontend
# =============================================================================

set -euo pipefail

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
ENVIRONMENT="${1:-development}"
SERVICE="${2:-all}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Function: Print colored output
print_color() {
    local color=$1
    local message=$2
    echo -e "${color}${message}${NC}"
}

# Function: Print section header
print_header() {
    echo ""
    print_color "$BLUE" "=============================================="
    print_color "$BLUE" "$1"
    print_color "$BLUE" "=============================================="
}

# Function: Check required tools
check_requirements() {
    print_header "Checking Requirements"

    local requirements=(
        "git"
        "docker"
        "npm"
        "python3"
    )

    for cmd in "${requirements[@]}"; do
        if command -v "$cmd" &> /dev/null; then
            print_color "$GREEN" "✓ $cmd is installed"
        else
            print_color "$RED" "✗ $cmd is not installed"
            exit 1
        fi
    done

    # Check environment-specific tools
    case $ENVIRONMENT in
        production|staging)
            if command -v railway &> /dev/null; then
                print_color "$GREEN" "✓ Railway CLI is installed"
            else
                print_color "$YELLOW" "⚠ Railway CLI is not installed (installing...)"
                npm install -g @railway/cli
            fi

            if command -v vercel &> /dev/null; then
                print_color "$GREEN" "✓ Vercel CLI is installed"
            else
                print_color "$YELLOW" "⚠ Vercel CLI is not installed (installing...)"
                npm install -g vercel
            fi
            ;;
    esac
}

# Function: Load environment variables
load_env() {
    print_header "Loading Environment: $ENVIRONMENT"

    local env_file=""
    case $ENVIRONMENT in
        development|dev)
            env_file="$PROJECT_ROOT/.env.development"
            ;;
        staging|stage)
            env_file="$PROJECT_ROOT/.env.staging"
            ;;
        production|prod)
            env_file="$PROJECT_ROOT/.env.production"
            ;;
        *)
            print_color "$RED" "Unknown environment: $ENVIRONMENT"
            exit 1
            ;;
    esac

    if [ -f "$env_file" ]; then
        print_color "$GREEN" "Loading $env_file"
        set -a
        source "$env_file"
        set +a
    else
        print_color "$YELLOW" "Warning: $env_file not found"
    fi
}

# Function: Run tests before deployment
run_tests() {
    print_header "Running Pre-deployment Tests"

    if [ "$SKIP_TESTS" = "true" ]; then
        print_color "$YELLOW" "⚠ Skipping tests (SKIP_TESTS=true)"
        return
    fi

    case $SERVICE in
        backend|all)
            print_color "$BLUE" "Running backend tests..."
            cd "$PROJECT_ROOT/backend"
            python -m pytest tests/unit/ -v --tb=short || {
                print_color "$RED" "Backend tests failed!"
                exit 1
            }
            ;;
    esac

    case $SERVICE in
        frontend|all)
            print_color "$BLUE" "Running frontend tests..."
            cd "$PROJECT_ROOT/frontend"
            npm run test:ci || {
                print_color "$RED" "Frontend tests failed!"
                exit 1
            }
            ;;
    esac

    print_color "$GREEN" "✓ All tests passed"
}

# Function: Build Docker images
build_docker() {
    print_header "Building Docker Images"

    case $SERVICE in
        backend|all)
            print_color "$BLUE" "Building backend image..."
            cd "$PROJECT_ROOT/backend"
            docker build -t ankio-backend:$TIMESTAMP \
                --build-arg ENV=$ENVIRONMENT \
                --cache-from ankio-backend:latest \
                .
            docker tag ankio-backend:$TIMESTAMP ankio-backend:latest
            ;;
    esac

    case $SERVICE in
        frontend|all)
            print_color "$BLUE" "Building frontend image..."
            cd "$PROJECT_ROOT/frontend"
            docker build -t ankio-frontend:$TIMESTAMP \
                --build-arg ENV=$ENVIRONMENT \
                --build-arg NEXT_PUBLIC_API_URL="${API_URL:-http://localhost:8000}" \
                --cache-from ankio-frontend:latest \
                .
            docker tag ankio-frontend:$TIMESTAMP ankio-frontend:latest
            ;;
    esac

    print_color "$GREEN" "✓ Docker images built successfully"
}

# Function: Deploy to development (local)
deploy_development() {
    print_header "Deploying to Development (Local)"

    cd "$PROJECT_ROOT"

    # Stop existing containers
    docker-compose down

    # Start services
    docker-compose up -d --build

    # Wait for services to be healthy
    print_color "$BLUE" "Waiting for services to be healthy..."
    sleep 5

    # Check health
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        print_color "$GREEN" "✓ Backend is healthy"
    else
        print_color "$RED" "✗ Backend health check failed"
        docker-compose logs backend
        exit 1
    fi

    if curl -f http://localhost:3000 > /dev/null 2>&1; then
        print_color "$GREEN" "✓ Frontend is healthy"
    else
        print_color "$RED" "✗ Frontend health check failed"
        docker-compose logs frontend
        exit 1
    fi

    print_color "$GREEN" "✓ Development deployment successful"
    print_color "$BLUE" "Backend: http://localhost:8000"
    print_color "$BLUE" "Frontend: http://localhost:3000"
}

# Function: Deploy backend to Railway
deploy_backend_railway() {
    print_header "Deploying Backend to Railway ($ENVIRONMENT)"

    cd "$PROJECT_ROOT/backend"

    # Select Railway service based on environment
    local service_name=""
    case $ENVIRONMENT in
        staging)
            service_name="ankio-backend-staging"
            ;;
        production)
            service_name="ankio-backend-prod"
            ;;
        *)
            print_color "$RED" "Invalid environment for Railway deployment"
            exit 1
            ;;
    esac

    # Deploy using Railway CLI
    print_color "$BLUE" "Deploying to Railway service: $service_name"
    railway up --service "$service_name" --detach

    # Get deployment URL
    local deploy_url=$(railway variables get RAILWAY_PUBLIC_DOMAIN --service "$service_name")
    print_color "$GREEN" "✓ Backend deployed to: https://$deploy_url"

    # Health check
    print_color "$BLUE" "Running health check..."
    for i in {1..30}; do
        if curl -f "https://$deploy_url/health" > /dev/null 2>&1; then
            print_color "$GREEN" "✓ Backend is healthy"
            return 0
        fi
        print_color "$YELLOW" "Waiting for backend to be ready... ($i/30)"
        sleep 10
    done

    print_color "$RED" "✗ Backend health check failed"
    exit 1
}

# Function: Deploy frontend to Vercel
deploy_frontend_vercel() {
    print_header "Deploying Frontend to Vercel ($ENVIRONMENT)"

    cd "$PROJECT_ROOT/frontend"

    # Build frontend
    print_color "$BLUE" "Building frontend..."
    npm run build

    # Deploy using Vercel CLI
    local deploy_flags=""
    case $ENVIRONMENT in
        production)
            deploy_flags="--prod"
            ;;
        staging)
            deploy_flags=""
            ;;
        *)
            print_color "$RED" "Invalid environment for Vercel deployment"
            exit 1
            ;;
    esac

    print_color "$BLUE" "Deploying to Vercel..."
    local deploy_url=$(vercel $deploy_flags --token="$VERCEL_TOKEN" --yes | tail -1)
    print_color "$GREEN" "✓ Frontend deployed to: $deploy_url"

    # Run Lighthouse check
    if command -v lighthouse &> /dev/null; then
        print_color "$BLUE" "Running Lighthouse performance check..."
        lighthouse "$deploy_url" \
            --output=json \
            --output-path="$PROJECT_ROOT/lighthouse-$TIMESTAMP.json" \
            --only-categories=performance,accessibility,best-practices,seo \
            --quiet

        # Parse scores
        local perf_score=$(jq '.categories.performance.score * 100' "$PROJECT_ROOT/lighthouse-$TIMESTAMP.json")
        print_color "$GREEN" "Performance Score: $perf_score/100"
    fi
}

# Function: Deploy to staging/production
deploy_cloud() {
    print_header "Deploying to $ENVIRONMENT"

    # Confirm production deployment
    if [ "$ENVIRONMENT" = "production" ]; then
        print_color "$YELLOW" "⚠️  You are about to deploy to PRODUCTION!"
        read -p "Are you sure? (yes/no): " confirm
        if [ "$confirm" != "yes" ]; then
            print_color "$RED" "Deployment cancelled"
            exit 0
        fi
    fi

    case $SERVICE in
        backend|all)
            deploy_backend_railway
            ;;
    esac

    case $SERVICE in
        frontend|all)
            deploy_frontend_vercel
            ;;
    esac

    # Run database migrations
    if [ "$SERVICE" = "backend" ] || [ "$SERVICE" = "all" ]; then
        print_header "Running Database Migrations"
        cd "$PROJECT_ROOT/backend"
        alembic upgrade head
        print_color "$GREEN" "✓ Migrations completed"
    fi
}

# Function: Rollback deployment
rollback() {
    print_header "Rolling Back Deployment"

    case $ENVIRONMENT in
        development)
            cd "$PROJECT_ROOT"
            docker-compose down
            docker-compose up -d
            ;;
        staging|production)
            if [ "$SERVICE" = "backend" ] || [ "$SERVICE" = "all" ]; then
                railway rollback --yes
            fi
            if [ "$SERVICE" = "frontend" ] || [ "$SERVICE" = "all" ]; then
                vercel rollback --yes
            fi
            ;;
    esac

    print_color "$GREEN" "✓ Rollback completed"
}

# Function: Show deployment status
show_status() {
    print_header "Deployment Status"

    case $ENVIRONMENT in
        development)
            docker-compose ps
            ;;
        staging|production)
            if command -v railway &> /dev/null; then
                railway status
            fi
            if command -v vercel &> /dev/null; then
                vercel ls
            fi
            ;;
    esac
}

# Function: Clean up old resources
cleanup() {
    print_header "Cleaning Up Old Resources"

    # Remove old Docker images
    print_color "$BLUE" "Removing old Docker images..."
    docker image prune -a -f --filter "until=7d"

    # Clean npm cache
    print_color "$BLUE" "Cleaning npm cache..."
    npm cache clean --force

    # Clean Python cache
    print_color "$BLUE" "Cleaning Python cache..."
    find "$PROJECT_ROOT" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    find "$PROJECT_ROOT" -type f -name "*.pyc" -delete 2>/dev/null || true

    print_color "$GREEN" "✓ Cleanup completed"
}

# Main execution
main() {
    print_header "Ankio Deployment Script"
    print_color "$BLUE" "Environment: $ENVIRONMENT"
    print_color "$BLUE" "Service: $SERVICE"
    print_color "$BLUE" "Timestamp: $TIMESTAMP"

    # Check if running in CI/CD environment
    if [ "${CI:-false}" = "true" ]; then
        print_color "$BLUE" "Running in CI/CD environment"
        SKIP_TESTS="true"
    else
        SKIP_TESTS="${SKIP_TESTS:-false}"
    fi

    # Parse additional flags
    case "${3:-}" in
        --rollback)
            rollback
            exit 0
            ;;
        --status)
            show_status
            exit 0
            ;;
        --cleanup)
            cleanup
            exit 0
            ;;
    esac

    # Run deployment pipeline
    check_requirements
    load_env
    run_tests
    build_docker

    case $ENVIRONMENT in
        development|dev)
            deploy_development
            ;;
        staging|stage|production|prod)
            deploy_cloud
            ;;
        *)
            print_color "$RED" "Unknown environment: $ENVIRONMENT"
            exit 1
            ;;
    esac

    print_header "Deployment Complete!"
    print_color "$GREEN" "✓ Successfully deployed $SERVICE to $ENVIRONMENT"
}

# Run main function
main "$@"