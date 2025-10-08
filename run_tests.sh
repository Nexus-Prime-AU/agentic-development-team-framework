#!/bin/bash

# Test Execution Script for Autonomous SDLC Framework
# Created by: Terry (Test Engineer)
# Date: 2025-10-05

echo "=================================="
echo "Autonomous SDLC Framework - Test Suite"
echo "=================================="
echo ""

# Colors for output
GREEN='\033[0.32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    echo -e "${RED}ERROR: pytest is not installed${NC}"
    echo "Please run: pip install -r requirements.txt"
    exit 1
fi

echo "Starting test execution..."
echo ""

# Run security tests (HIGHEST PRIORITY)
echo -e "${YELLOW}=== Running Security Tests (CRITICAL) ===${NC}"
pytest tests/security/ -v -m security --tb=short
SECURITY_EXIT=$?

if [ $SECURITY_EXIT -eq 0 ]; then
    echo -e "${GREEN}✓ Security tests PASSED${NC}"
else
    echo -e "${RED}✗ Security tests FAILED${NC}"
fi

echo ""

# Run unit tests
echo -e "${YELLOW}=== Running Unit Tests ===${NC}"
pytest tests/unit/ -v -m unit --tb=short
UNIT_EXIT=$?

if [ $UNIT_EXIT -eq 0 ]; then
    echo -e "${GREEN}✓ Unit tests PASSED${NC}"
else
    echo -e "${RED}✗ Unit tests FAILED${NC}"
fi

echo ""

# Run all tests with coverage
echo -e "${YELLOW}=== Running All Tests with Coverage ===${NC}"
pytest tests/ --cov=src --cov-report=html --cov-report=term-missing --cov-fail-under=80 -v
COVERAGE_EXIT=$?

if [ $COVERAGE_EXIT -eq 0 ]; then
    echo -e "${GREEN}✓ Coverage target (80%) ACHIEVED${NC}"
else
    echo -e "${RED}✗ Coverage target (80%) NOT MET${NC}"
fi

echo ""
echo "=================================="
echo "Test Execution Summary"
echo "=================================="
echo ""

if [ $SECURITY_EXIT -eq 0 ] && [ $UNIT_EXIT -eq 0 ] && [ $COVERAGE_EXIT -eq 0 ]; then
    echo -e "${GREEN}✓✓✓ ALL TESTS PASSED ✓✓✓${NC}"
    echo -e "${GREEN}✓ Security Tests: PASSED${NC}"
    echo -e "${GREEN}✓ Unit Tests: PASSED${NC}"
    echo -e "${GREEN}✓ Coverage: >= 80%${NC}"
    echo ""
    echo "Coverage report generated in: htmlcov/index.html"
    exit 0
else
    echo -e "${RED}✗✗✗ SOME TESTS FAILED ✗✗✗${NC}"
    [ $SECURITY_EXIT -ne 0 ] && echo -e "${RED}✗ Security Tests: FAILED${NC}"
    [ $UNIT_EXIT -ne 0 ] && echo -e "${RED}✗ Unit Tests: FAILED${NC}"
    [ $COVERAGE_EXIT -ne 0 ] && echo -e "${RED}✗ Coverage: < 80%${NC}"
    echo ""
    echo "Please review test output above for details."
    exit 1
fi
