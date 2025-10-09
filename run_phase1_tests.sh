#!/bin/bash

# Test runner script for Phase 1 Foundation
# This script runs all tests and verifies 100% code coverage

echo "========================================="
echo "Running Phase 1 Foundation Test Suite"
echo "========================================="
echo ""

# Change to project directory
cd "$(dirname "$0")"

echo "Running tests with coverage..."
echo ""

python -m pytest \
    tests/test_web_server.py \
    tests/test_process_manager.py \
    tests/test_data_store.py \
    --cov=src/web_server \
    --cov-report=term-missing \
    --cov-fail-under=100 \
    -v

EXIT_CODE=$?

echo ""
echo "========================================="
if [ $EXIT_CODE -eq 0 ]; then
    echo "✓ All tests passed with 100% coverage!"
else
    echo "✗ Tests failed or coverage below 100%"
fi
echo "========================================="

exit $EXIT_CODE
