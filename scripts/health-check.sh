#!/bin/bash

# Health Check Script for Ankio Production Services
# Performs comprehensive health checks on all services

set -euo pipefail

# Configuration
BACKEND_URL="${BACKEND_URL:-https://api.yourdomain.com}"
FRONTEND_URL="${FRONTEND_URL:-https://yourdomain.com}"
TIMEOUT="${TIMEOUT:-10}"
SLACK_WEBHOOK="${SLACK_WEBHOOK:-}"
LOG_FILE="/var/log/ankio/health-check.log"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Exit codes
EXIT_OK=0
EXIT_WARNING=1
EXIT_CRITICAL=2

# Health status
OVERALL_STATUS=$EXIT_OK
FAILED_CHECKS=()

# Logging function
log() {
    local level=$1
    shift
    local message="$@"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo "[$timestamp] [$level] $message" | tee -a "$LOG_FILE"
}

# Send alert to Slack
send_alert() {
    local status=$1
    local message=$2

    if [ -n "$SLACK_WEBHOOK" ]; then
        local color="good"
        [ "$status" = "WARNING" ] && color="warning"
        [ "$status" = "CRITICAL" ] && color="danger"

        curl -X POST "$SLACK_WEBHOOK" \
            -H 'Content-Type: application/json' \
            -d "{
                \"attachments\": [{
                    \"color\": \"$color\",
                    \"title\": \"Health Check Alert - $status\",
                    \"text\": \"$message\",
                    \"timestamp\": $(date +%s)
                }]
            }" 2>/dev/null || log "ERROR" "Failed to send Slack alert"
    fi
}

# Check HTTP endpoint
check_http() {
    local name=$1
    local url=$2
    local expected_status=${3:-200}

    log "INFO" "Checking $name at $url"

    local response=$(curl -s -o /dev/null -w "%{http_code}" --max-time "$TIMEOUT" "$url" 2>/dev/null || echo "000")

    if [ "$response" = "$expected_status" ]; then
        log "INFO" "✓ $name is healthy (HTTP $response)"
        echo -e "${GREEN}✓${NC} $name is healthy"
        return 0
    else
        log "ERROR" "✗ $name is unhealthy (HTTP $response, expected $expected_status)"
        echo -e "${RED}✗${NC} $name is unhealthy (HTTP $response)"
        FAILED_CHECKS+=("$name")
        OVERALL_STATUS=$EXIT_CRITICAL
        return 1
    fi
}

# Check database connection
check_database() {
    local name="PostgreSQL Database"
    log "INFO" "Checking $name"

    if PGPASSWORD="${DB_PASSWORD}" psql -h "${DB_HOST:-localhost}" \
        -U "${DB_USER:-ankio}" -d "${DB_NAME:-ankio_production}" \
        -c "SELECT 1" &>/dev/null; then
        log "INFO" "✓ $name is healthy"
        echo -e "${GREEN}✓${NC} $name is healthy"
        return 0
    else
        log "ERROR" "✗ $name is unhealthy"
        echo -e "${RED}✗${NC} $name is unhealthy"
        FAILED_CHECKS+=("$name")
        OVERALL_STATUS=$EXIT_CRITICAL
        return 1
    fi
}

# Check Redis connection
check_redis() {
    local name="Redis Cache"
    log "INFO" "Checking $name"

    if redis-cli -h "${REDIS_HOST:-localhost}" -p "${REDIS_PORT:-6379}" \
        ${REDIS_PASSWORD:+-a "$REDIS_PASSWORD"} ping &>/dev/null; then
        log "INFO" "✓ $name is healthy"
        echo -e "${GREEN}✓${NC} $name is healthy"
        return 0
    else
        log "ERROR" "✗ $name is unhealthy"
        echo -e "${RED}✗${NC} $name is unhealthy"
        FAILED_CHECKS+=("$name")
        OVERALL_STATUS=$EXIT_CRITICAL
        return 1
    fi
}

# Check disk space
check_disk_space() {
    local threshold=${1:-90}
    local name="Disk Space"
    log "INFO" "Checking $name"

    local usage=$(df -h / | awk 'NR==2 {print int($5)}')

    if [ "$usage" -lt "$threshold" ]; then
        log "INFO" "✓ $name is healthy (${usage}% used)"
        echo -e "${GREEN}✓${NC} $name is healthy (${usage}% used)"
        return 0
    else
        log "WARNING" "⚠ $name warning (${usage}% used, threshold: ${threshold}%)"
        echo -e "${YELLOW}⚠${NC} $name warning (${usage}% used)"
        [ "$OVERALL_STATUS" -eq "$EXIT_OK" ] && OVERALL_STATUS=$EXIT_WARNING
        return 1
    fi
}

# Check memory usage
check_memory() {
    local threshold=${1:-90}
    local name="Memory Usage"
    log "INFO" "Checking $name"

    local usage=$(free | awk 'NR==2 {print int($3/$2 * 100)}')

    if [ "$usage" -lt "$threshold" ]; then
        log "INFO" "✓ $name is healthy (${usage}% used)"
        echo -e "${GREEN}✓${NC} $name is healthy (${usage}% used)"
        return 0
    else
        log "WARNING" "⚠ $name warning (${usage}% used, threshold: ${threshold}%)"
        echo -e "${YELLOW}⚠${NC} $name warning (${usage}% used)"
        [ "$OVERALL_STATUS" -eq "$EXIT_OK" ] && OVERALL_STATUS=$EXIT_WARNING
        return 1
    fi
}

# Check SSL certificate expiry
check_ssl_cert() {
    local domain=$1
    local name="SSL Certificate for $domain"
    log "INFO" "Checking $name"

    local expiry_date=$(echo | openssl s_client -servername "$domain" \
        -connect "$domain:443" 2>/dev/null | openssl x509 -noout -enddate \
        2>/dev/null | cut -d= -f2)

    if [ -z "$expiry_date" ]; then
        log "ERROR" "✗ Failed to check $name"
        echo -e "${RED}✗${NC} Failed to check $name"
        FAILED_CHECKS+=("$name")
        return 1
    fi

    local expiry_epoch=$(date -d "$expiry_date" +%s 2>/dev/null || date -j -f "%b %d %T %Y %Z" "$expiry_date" +%s)
    local current_epoch=$(date +%s)
    local days_left=$(( (expiry_epoch - current_epoch) / 86400 ))

    if [ "$days_left" -gt 30 ]; then
        log "INFO" "✓ $name is healthy (expires in $days_left days)"
        echo -e "${GREEN}✓${NC} $name is healthy (expires in $days_left days)"
        return 0
    elif [ "$days_left" -gt 7 ]; then
        log "WARNING" "⚠ $name warning (expires in $days_left days)"
        echo -e "${YELLOW}⚠${NC} $name warning (expires in $days_left days)"
        [ "$OVERALL_STATUS" -eq "$EXIT_OK" ] && OVERALL_STATUS=$EXIT_WARNING
        return 1
    else
        log "ERROR" "✗ $name critical (expires in $days_left days)"
        echo -e "${RED}✗${NC} $name critical (expires in $days_left days)"
        FAILED_CHECKS+=("$name")
        OVERALL_STATUS=$EXIT_CRITICAL
        return 1
    fi
}

# Check Docker containers
check_docker_containers() {
    local name="Docker Containers"
    log "INFO" "Checking $name"

    local unhealthy=$(docker ps --filter health=unhealthy --format "{{.Names}}" 2>/dev/null)

    if [ -z "$unhealthy" ]; then
        log "INFO" "✓ All containers are healthy"
        echo -e "${GREEN}✓${NC} All containers are healthy"
        return 0
    else
        log "ERROR" "✗ Unhealthy containers: $unhealthy"
        echo -e "${RED}✗${NC} Unhealthy containers: $unhealthy"
        FAILED_CHECKS+=("$name")
        OVERALL_STATUS=$EXIT_CRITICAL
        return 1
    fi
}

# Main execution
main() {
    echo "========================================="
    echo "Ankio Production Health Check"
    echo "Started at: $(date)"
    echo "========================================="

    # Create log directory if it doesn't exist
    mkdir -p "$(dirname "$LOG_FILE")"

    # Run health checks
    check_http "Backend API" "$BACKEND_URL/health"
    check_http "Frontend" "$FRONTEND_URL"
    check_http "Backend Metrics" "$BACKEND_URL/metrics"
    check_database
    check_redis
    check_disk_space 85
    check_memory 85
    check_ssl_cert "${BACKEND_URL#https://}"
    check_ssl_cert "${FRONTEND_URL#https://}"
    check_docker_containers

    echo "========================================="

    # Report results
    if [ "$OVERALL_STATUS" -eq "$EXIT_OK" ]; then
        log "INFO" "All health checks passed"
        echo -e "${GREEN}✓ All health checks passed${NC}"
        send_alert "OK" "All systems operational"
    elif [ "$OVERALL_STATUS" -eq "$EXIT_WARNING" ]; then
        log "WARNING" "Some health checks have warnings"
        echo -e "${YELLOW}⚠ Some health checks have warnings${NC}"
        send_alert "WARNING" "System warnings detected"
    else
        log "ERROR" "Health checks failed for: ${FAILED_CHECKS[*]}"
        echo -e "${RED}✗ Health checks failed${NC}"
        echo "Failed checks: ${FAILED_CHECKS[*]}"
        send_alert "CRITICAL" "Failed checks: ${FAILED_CHECKS[*]}"
    fi

    echo "========================================="
    echo "Completed at: $(date)"

    exit "$OVERALL_STATUS"
}

# Run main function
main "$@"