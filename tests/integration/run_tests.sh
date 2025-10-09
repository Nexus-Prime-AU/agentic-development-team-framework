#!/bin/bash
#
# SDLC Framework Integration Tests - Test Runner Script
#
# This script:
# 1. Checks if web server is running
# 2. Installs dependencies if needed
# 3. Runs integration tests
# 4. Displays screenshot summary
#
# Usage:
#   ./run_tests.sh           # Run in headless mode
#   ./run_tests.sh headed    # Run with browser visible
#

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
BASE_URL=${BASE_URL:-"http://localhost:5000"}
HEADLESS=${HEADLESS:-"true"}

# Check if headed mode requested
if [ "$1" == "headed" ]; then
    HEADLESS="false"
fi

echo "========================================="
echo "SDLC Framework Integration Test Runner"
echo "========================================="
echo ""

# Check if web server is running
echo "Checking if web server is running at ${BASE_URL}..."
if curl -sf "${BASE_URL}/api/health" > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Web server is running${NC}"
else
    echo -e "${RED}✗ Web server is not running${NC}"
    echo ""
    echo "Please start the web server first:"
    echo "  cd /Users/shanespeering/Dev/dev\ team\ 1a"
    echo "  python -m src.web_server.app"
    echo ""
    exit 1
fi

echo ""

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "Installing npm dependencies..."
    npm install
    echo -e "${GREEN}✓ Dependencies installed${NC}"
    echo ""
fi

# Create screenshots directory if it doesn't exist
mkdir -p screenshots

echo "Running integration tests..."
echo "  Base URL: ${BASE_URL}"
echo "  Headless: ${HEADLESS}"
echo ""

# Run tests
export BASE_URL
export HEADLESS

npm test

# Check exit code
TEST_EXIT_CODE=$?

echo ""
echo "========================================="

if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo -e "${GREEN}✓ All tests passed!${NC}"

    # Count screenshots
    SCREENSHOT_COUNT=$(ls screenshots/*.png 2>/dev/null | wc -l)
    echo ""
    echo "Screenshots captured: ${SCREENSHOT_COUNT}"
    echo "Screenshot directory: $(pwd)/screenshots"
    echo ""
    echo "View test results:"
    echo "  cat TEST_RESULTS.md"
    echo ""
    echo "View screenshots:"
    echo "  open screenshots/"
else
    echo -e "${RED}✗ Some tests failed${NC}"
    echo ""
    echo "Check screenshots for details:"
    echo "  open screenshots/"
    echo ""
    echo "Run tests with browser visible for debugging:"
    echo "  ./run_tests.sh headed"
fi

echo "========================================="

exit $TEST_EXIT_CODE
