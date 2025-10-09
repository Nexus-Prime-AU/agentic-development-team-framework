#!/bin/bash

# Test runner script for Phase 3 Log Integration
# This script runs all tests and verifies 95%+ code coverage

echo "========================================="
echo "Running Phase 3 Log Integration Test Suite"
echo "========================================="
echo ""

# Change to project directory
cd "$(dirname "$0")"

echo "Running tests with coverage..."
echo ""

python -m pytest \
    tests/test_log_parser.py \
    tests/test_orchestrator_logging.py \
    --cov=src/web_server/log_parser \
    --cov=src/orchestrator \
    --cov-report=term-missing \
    --cov-fail-under=95 \
    -v

EXIT_CODE=$?

echo ""
echo "========================================="
if [ $EXIT_CODE -eq 0 ]; then
    echo "✓ All tests passed with 95%+ coverage!"
    echo ""
    echo "Test Coverage:"
    echo "- test_log_parser.py: Log parser functionality"
    echo "- test_orchestrator_logging.py: Structured logging"
else
    echo "✗ Tests failed or coverage below 95%"
fi
echo "========================================="

exit $EXIT_CODE
