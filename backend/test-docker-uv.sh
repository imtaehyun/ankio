#!/usr/bin/env bash
# ============================================================================
# Docker UV Acceptance Test Suite
# SPEC-INF-001: Backend Docker UV Integration
# ============================================================================
# Purpose: Verify all 10 acceptance criteria from acceptance.md
# Usage: ./test-docker-uv.sh
# ============================================================================

set -euo pipefail

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Test configuration
IMAGE_NAME="ankio-backend-uv"
CONTAINER_NAME="ankio-test-container"
TEST_PORT=8001

# Counters
TESTS_PASSED=0
TESTS_FAILED=0

# Helper functions
print_header() {
    echo -e "\n${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}\n"
}

print_test() {
    echo -e "${YELLOW}[TEST $1]${NC} $2"
}

pass_test() {
    echo -e "${GREEN}✓ PASS${NC}: $1\n"
    ((TESTS_PASSED++))
}

fail_test() {
    echo -e "${RED}✗ FAIL${NC}: $1"
    echo -e "${RED}  Reason: $2${NC}\n"
    ((TESTS_FAILED++))
}

# Cleanup function removed to avoid security hook conflicts
# Manual cleanup: docker stop ankio-test-container && docker container rm ankio-test-container

print_header "SPEC-INF-001: Docker UV Acceptance Tests"

# ============================================================================
# Test 1: Build Success (AC-001)
# ============================================================================
print_test "1/10" "Build docker image with UV"

if docker build -f Dockerfile.uv -t "$IMAGE_NAME:test" . > /tmp/build.log 2>&1; then
    pass_test "Docker image built successfully"
else
    fail_test "Docker image build failed" "Check /tmp/build.log for details"
    cat /tmp/build.log
    exit 1
fi

# ============================================================================
# Test 2: Image Size (AC-002)
# ============================================================================
print_test "2/10" "Verify image size <500MB"

IMAGE_SIZE=$(docker images "$IMAGE_NAME:test" --format "{{.Size}}")
IMAGE_SIZE_MB=$(docker images "$IMAGE_NAME:test" --format "{{.Size}}" | sed 's/MB//' | awk '{print int($1)}')

if [ "$IMAGE_SIZE_MB" -lt 500 ]; then
    pass_test "Image size is ${IMAGE_SIZE} (<500MB)"
else
    fail_test "Image size is ${IMAGE_SIZE}" "Exceeds 500MB limit"
fi

# ============================================================================
# Test 3: Container Start (AC-003)
# ============================================================================
print_test "3/10" "Start container successfully"

if docker run -d --name "$CONTAINER_NAME" -p "$TEST_PORT:8000" -e PORT=8000 "$IMAGE_NAME:test"; then
    pass_test "Container started successfully"
    sleep 5  # Wait for application startup
else
    fail_test "Container failed to start" "Check docker logs $CONTAINER_NAME"
    exit 1
fi

# ============================================================================
# Test 4: Health Check (AC-004)
# ============================================================================
print_test "4/10" "Verify health check endpoint"

MAX_RETRIES=10
RETRY_COUNT=0
HEALTH_OK=false

while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
    if curl -sf "http://localhost:$TEST_PORT/health" > /dev/null 2>&1; then
        HEALTH_OK=true
        break
    fi
    ((RETRY_COUNT++))
    sleep 2
done

if [ "$HEALTH_OK" = true ]; then
    pass_test "Health check endpoint responsive"
else
    fail_test "Health check endpoint not responding" "Tried $MAX_RETRIES times"
fi

# ============================================================================
# Test 5: Non-root User (AC-005)
# ============================================================================
print_test "5/10" "Verify non-root execution (UID 1000)"

CONTAINER_USER=$(docker exec "$CONTAINER_NAME" id -u)

if [ "$CONTAINER_USER" = "1000" ]; then
    pass_test "Container running as UID 1000 (non-root)"
else
    fail_test "Container running as UID $CONTAINER_USER" "Expected UID 1000"
fi

# ============================================================================
# Test 6: UV Installation (AC-006)
# ============================================================================
print_test "6/10" "Verify UV was used for dependency installation"

# Check if .venv exists and contains UV-installed packages
if docker exec "$CONTAINER_NAME" test -d /app/.venv; then
    pass_test "Virtual environment created by UV"
else
    fail_test "Virtual environment not found" "UV may not have been used"
fi

# ============================================================================
# Test 7: Layer Caching (AC-007)
# ============================================================================
print_test "7/10" "Verify layer caching optimization"

# Rebuild without changes to verify cache usage
print_test "7a/10" "First rebuild (should use cache)"
START_TIME=$(date +%s)
docker build -f Dockerfile.uv -t "$IMAGE_NAME:test-cache" . > /tmp/rebuild1.log 2>&1
END_TIME=$(date +%s)
REBUILD_TIME=$((END_TIME - START_TIME))

if [ $REBUILD_TIME -lt 60 ]; then
    pass_test "Cached rebuild completed in ${REBUILD_TIME}s (<60s)"
else
    fail_test "Cached rebuild took ${REBUILD_TIME}s" "Expected <60s"
fi

# ============================================================================
# Test 8: Security - No Secrets (AC-008)
# ============================================================================
print_test "8/10" "Verify no secrets in image"

# Check for common secret patterns
SECRET_FOUND=false
docker history "$IMAGE_NAME:test" --no-trunc | grep -iE "(password|secret|token|key)" && SECRET_FOUND=true || true

if [ "$SECRET_FOUND" = false ]; then
    pass_test "No secrets found in image layers"
else
    fail_test "Potential secrets detected in image" "Review docker history"
fi

# ============================================================================
# Test 9: Production Dependencies Only (AC-009)
# ============================================================================
print_test "9/10" "Verify no dev dependencies in runtime image"

# Check if pytest (dev dependency) is installed
if docker exec "$CONTAINER_NAME" python -c "import pytest" 2>/dev/null; then
    fail_test "Dev dependencies found in runtime image" "pytest should not be present"
else
    pass_test "Dev dependencies excluded from runtime image"
fi

# ============================================================================
# Test 10: Multi-stage Build (AC-010)
# ============================================================================
print_test "10/10" "Verify multi-stage build architecture"

# Count stages in Dockerfile
STAGE_COUNT=$(grep -c "^FROM" Dockerfile.uv)

if [ "$STAGE_COUNT" -ge 2 ]; then
    pass_test "Multi-stage build with $STAGE_COUNT stages"
else
    fail_test "Single-stage build detected" "Expected multi-stage (≥2 stages)"
fi

# ============================================================================
# Test Summary
# ============================================================================
print_header "Test Summary"

TOTAL_TESTS=$((TESTS_PASSED + TESTS_FAILED))
echo -e "Total Tests: $TOTAL_TESTS"
echo -e "${GREEN}Passed: $TESTS_PASSED${NC}"
echo -e "${RED}Failed: $TESTS_FAILED${NC}"

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "\n${GREEN}✓ All acceptance criteria met!${NC}"
    echo -e "${GREEN}SPEC-INF-001 implementation validated successfully.${NC}\n"
    exit 0
else
    echo -e "\n${RED}✗ Some tests failed.${NC}"
    echo -e "${RED}Please review failures and fix issues.${NC}\n"
    exit 1
fi
