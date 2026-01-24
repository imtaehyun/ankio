#!/bin/bash

# Test runner script for all tests

echo "🧪 Running Ankio test suites..."

# Run Frontend tests
echo "📦 Running frontend tests..."
cd frontend
npm test
FRONTEND_TEST=$?
cd ..

# Run Backend tests
echo "🔧 Running backend tests..."
cd backend
pytest tests/ -v --cov=app --cov-report=term-missing
BACKEND_TEST=$?
cd ..

# Run Integration tests if they exist
if [ -d "tests/integration" ]; then
    echo "🔗 Running integration tests..."
    pytest tests/integration/ -v
    INTEGRATION_TEST=$?
else
    INTEGRATION_TEST=0
fi

# Summary
echo ""
echo "📊 Test Results Summary:"
echo "------------------------"
[ $FRONTEND_TEST -eq 0 ] && echo "✅ Frontend: PASSED" || echo "❌ Frontend: FAILED"
[ $BACKEND_TEST -eq 0 ] && echo "✅ Backend: PASSED" || echo "❌ Backend: FAILED"
[ $INTEGRATION_TEST -eq 0 ] && echo "✅ Integration: PASSED" || echo "❌ Integration: FAILED"

# Exit with failure if any test failed
if [ $FRONTEND_TEST -ne 0 ] || [ $BACKEND_TEST -ne 0 ] || [ $INTEGRATION_TEST -ne 0 ]; then
    exit 1
fi

echo ""
echo "🎉 All tests passed!"
exit 0