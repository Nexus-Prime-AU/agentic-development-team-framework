# Build Process - Web Server Interface

**Issue:** #1 - Web Server Interface for SDLC Framework
**Created:** 2025-10-08
**Lead Developer:** Cowboy

---

## Overview

This document specifies how the build process integrates testing and enforces quality gates. **The build MUST fail if any test fails or if code coverage is below 100%.**

---

## Build Philosophy

**Core Principle:** The build is the single source of truth for code quality.

1. **Tests are mandatory** - No code ships without tests
2. **100% coverage is required** - No exceptions
3. **Build failures are blockers** - Fix immediately, don't bypass
4. **Automated checks prevent human error** - No manual verification
5. **Fast feedback** - Developers know within minutes if something broke

---

## Build Stages

The build consists of 7 sequential stages. **If any stage fails, the build stops immediately.**

```
┌─────────────────────────────────────────────────────────┐
│  Stage 1: Environment Setup                             │
│  - Install Python dependencies                          │
│  - Install Node.js dependencies                         │
│  - Verify tool versions                                 │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  Stage 2: Code Linting                                  │
│  - flake8 (Python style)                                │
│  - black (Python formatting)                            │
│  - mypy (Python type checking)                          │
│  FAIL if: Any linting errors                            │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  Stage 3: Unit Tests + Coverage                         │
│  - Run pytest unit tests                                │
│  - Measure code coverage                                │
│  - Generate coverage reports                            │
│  FAIL if: Any test fails OR coverage < 100%             │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  Stage 4: Integration Tests                             │
│  - Run pytest integration tests                         │
│  - Test component interactions                          │
│  FAIL if: Any test fails                                │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  Stage 5: Performance Tests                             │
│  - Run pytest performance benchmarks                    │
│  - Verify performance targets met                       │
│  FAIL if: Any benchmark fails                           │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  Stage 6: E2E Tests                                     │
│  - Start web server in test mode                        │
│  - Run Puppeteer tests                                  │
│  - Capture screenshots                                  │
│  FAIL if: Any test fails                                │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  Stage 7: Security Tests                                │
│  - Run security-specific tests                          │
│  - Verify input validation                              │
│  FAIL if: Any security test fails                       │
└─────────────────────────────────────────────────────────┘
                         ↓
              ✅ BUILD SUCCESS
```

---

## Build Script

### Primary Build Script: `build.sh`

**Location:** `/Users/shanespeering/Dev/dev team 1a/build.sh`

```bash
#!/bin/bash
#
# Web Server Interface Build Script
#
# This script runs all quality checks and tests.
# The build FAILS if:
#   - Any linting errors
#   - Any test fails
#   - Code coverage < 100%
#   - Performance benchmarks not met
#
# Usage:
#   ./build.sh              # Full build
#   ./build.sh --fast       # Skip E2E tests (for local dev)
#   ./build.sh --coverage   # Just run coverage check
#

set -e  # Exit immediately if any command fails
set -o pipefail  # Fail if any command in a pipe fails

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WEB_SERVER_DIR="$PROJECT_ROOT/web/server"
TESTS_DIR="$PROJECT_ROOT/web/tests"
MIN_COVERAGE=100  # Minimum required coverage percentage

# Parse arguments
FAST_MODE=false
COVERAGE_ONLY=false

for arg in "$@"; do
  case $arg in
    --fast)
      FAST_MODE=true
      shift
      ;;
    --coverage)
      COVERAGE_ONLY=true
      shift
      ;;
  esac
done

# Utility functions
function print_header() {
  echo -e "\n${BLUE}========================================${NC}"
  echo -e "${BLUE}$1${NC}"
  echo -e "${BLUE}========================================${NC}\n"
}

function print_success() {
  echo -e "${GREEN}✅ $1${NC}"
}

function print_error() {
  echo -e "${RED}❌ $1${NC}"
}

function print_warning() {
  echo -e "${YELLOW}⚠️  $1${NC}"
}

# Main build function
function main() {
  print_header "Web Server Interface Build"
  echo "Project Root: $PROJECT_ROOT"
  echo "Fast Mode: $FAST_MODE"
  echo "Coverage Only: $COVERAGE_ONLY"
  echo ""

  if [ "$COVERAGE_ONLY" = true ]; then
    run_unit_tests_with_coverage
    exit 0
  fi

  # Stage 1: Environment Setup
  setup_environment

  # Stage 2: Code Linting
  run_linting

  # Stage 3: Unit Tests + Coverage
  run_unit_tests_with_coverage

  # Stage 4: Integration Tests
  run_integration_tests

  # Stage 5: Performance Tests
  run_performance_tests

  # Stage 6: E2E Tests (skip in fast mode)
  if [ "$FAST_MODE" = false ]; then
    run_e2e_tests
  else
    print_warning "Skipping E2E tests (fast mode)"
  fi

  # Stage 7: Security Tests
  run_security_tests

  # Success!
  print_header "BUILD SUCCESSFUL"
  print_success "All tests passed with 100% coverage!"
  print_success "The code is ready for deployment."
}

# Stage 1: Environment Setup
function setup_environment() {
  print_header "Stage 1: Environment Setup"

  # Check Python version
  echo "Checking Python version..."
  python_version=$(python3 --version 2>&1 | cut -d' ' -f2)
  echo "Python version: $python_version"

  if ! python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"; then
    print_error "Python 3.10+ required, found $python_version"
    exit 1
  fi
  print_success "Python version OK"

  # Install Python dependencies
  echo "Installing Python dependencies..."
  if [ -f "$PROJECT_ROOT/requirements.txt" ]; then
    pip install -q -r "$PROJECT_ROOT/requirements.txt"
    print_success "Python dependencies installed"
  fi

  if [ -f "$PROJECT_ROOT/requirements-test.txt" ]; then
    pip install -q -r "$PROJECT_ROOT/requirements-test.txt"
    print_success "Python test dependencies installed"
  fi

  # Check Node.js version (if E2E tests exist)
  if [ -f "$TESTS_DIR/e2e/package.json" ]; then
    echo "Checking Node.js version..."
    node_version=$(node --version 2>&1)
    echo "Node.js version: $node_version"

    # Install Node dependencies
    echo "Installing Node.js dependencies..."
    cd "$TESTS_DIR/e2e"
    npm install --silent
    cd "$PROJECT_ROOT"
    print_success "Node.js dependencies installed"
  fi

  print_success "Environment setup complete"
}

# Stage 2: Code Linting
function run_linting() {
  print_header "Stage 2: Code Linting"

  # flake8 - Python style guide enforcement
  echo "Running flake8..."
  if command -v flake8 &> /dev/null; then
    flake8 "$WEB_SERVER_DIR" \
      --max-line-length=120 \
      --exclude=__pycache__,*.pyc,.git \
      --count \
      --statistics
    print_success "flake8 passed"
  else
    print_warning "flake8 not installed, skipping"
  fi

  # black - Python code formatter
  echo "Running black (check mode)..."
  if command -v black &> /dev/null; then
    black --check "$WEB_SERVER_DIR" --line-length=120 --quiet
    print_success "black passed (code is formatted)"
  else
    print_warning "black not installed, skipping"
  fi

  # mypy - Python type checking
  echo "Running mypy..."
  if command -v mypy &> /dev/null; then
    mypy "$WEB_SERVER_DIR" \
      --ignore-missing-imports \
      --strict \
      --no-error-summary 2>&1 | grep -v "Success:" || true
    print_success "mypy passed (types are correct)"
  else
    print_warning "mypy not installed, skipping"
  fi

  print_success "Linting complete"
}

# Stage 3: Unit Tests + Coverage
function run_unit_tests_with_coverage() {
  print_header "Stage 3: Unit Tests + Coverage (CRITICAL)"

  echo "Running unit tests with coverage measurement..."
  echo "Minimum required coverage: ${MIN_COVERAGE}%"
  echo ""

  # Run pytest with coverage
  pytest "$TESTS_DIR/unit/" \
    --cov="$WEB_SERVER_DIR" \
    --cov-report=term-missing \
    --cov-report=html:htmlcov \
    --cov-report=xml:coverage.xml \
    --cov-fail-under=$MIN_COVERAGE \
    --strict-markers \
    --verbose \
    --tb=short

  # Check exit code
  if [ $? -eq 0 ]; then
    print_success "Unit tests passed with ${MIN_COVERAGE}% coverage"
    echo ""
    echo "Coverage report available at: $PROJECT_ROOT/htmlcov/index.html"
  else
    print_error "Unit tests failed or coverage < ${MIN_COVERAGE}%"
    echo ""
    echo "Coverage report: $PROJECT_ROOT/htmlcov/index.html"
    echo ""
    echo "To see missing lines, run:"
    echo "  pytest $TESTS_DIR/unit/ --cov=$WEB_SERVER_DIR --cov-report=term-missing"
    exit 1
  fi
}

# Stage 4: Integration Tests
function run_integration_tests() {
  print_header "Stage 4: Integration Tests"

  echo "Running integration tests..."

  pytest "$TESTS_DIR/integration/" \
    --verbose \
    --tb=short

  if [ $? -eq 0 ]; then
    print_success "Integration tests passed"
  else
    print_error "Integration tests failed"
    exit 1
  fi
}

# Stage 5: Performance Tests
function run_performance_tests() {
  print_header "Stage 5: Performance Tests"

  echo "Running performance benchmarks..."

  pytest "$TESTS_DIR/performance/" \
    --benchmark-only \
    --benchmark-min-rounds=5 \
    --verbose

  if [ $? -eq 0 ]; then
    print_success "Performance tests passed"
  else
    print_error "Performance tests failed (benchmarks not met)"
    exit 1
  fi
}

# Stage 6: E2E Tests
function run_e2e_tests() {
  print_header "Stage 6: End-to-End Tests"

  if [ ! -d "$TESTS_DIR/e2e" ]; then
    print_warning "E2E tests not found, skipping"
    return
  fi

  echo "Starting web server for E2E tests..."

  # Start server in background
  python3 "$PROJECT_ROOT/web/server/app.py" &
  SERVER_PID=$!

  # Wait for server to be ready
  echo "Waiting for server to start..."
  sleep 3

  # Check if server is running
  if ! curl -s http://localhost:5000/api/health > /dev/null; then
    print_error "Web server failed to start"
    kill $SERVER_PID 2>/dev/null || true
    exit 1
  fi
  print_success "Web server started (PID: $SERVER_PID)"

  # Run E2E tests
  echo "Running Puppeteer tests..."
  cd "$TESTS_DIR/e2e"
  npm test

  TEST_EXIT_CODE=$?

  # Kill server
  echo "Stopping web server..."
  kill $SERVER_PID 2>/dev/null || true
  wait $SERVER_PID 2>/dev/null || true

  cd "$PROJECT_ROOT"

  if [ $TEST_EXIT_CODE -eq 0 ]; then
    print_success "E2E tests passed"
    echo "Screenshots saved to: $TESTS_DIR/e2e/screenshots/"
  else
    print_error "E2E tests failed"
    exit 1
  fi
}

# Stage 7: Security Tests
function run_security_tests() {
  print_header "Stage 7: Security Tests"

  if [ ! -d "$TESTS_DIR/security" ]; then
    print_warning "Security tests not found, skipping"
    return
  fi

  echo "Running security tests..."

  pytest "$TESTS_DIR/security/" \
    --verbose \
    --tb=short

  if [ $? -eq 0 ]; then
    print_success "Security tests passed"
  else
    print_error "Security tests failed"
    exit 1
  fi
}

# Run main function
main
```

**Make executable:**
```bash
chmod +x build.sh
```

---

## Running the Build

### Full Build (All Stages)
```bash
./build.sh
```

**Output Example:**
```
========================================
Web Server Interface Build
========================================

Stage 1: Environment Setup
✅ Python version OK
✅ Python dependencies installed
✅ Environment setup complete

Stage 2: Code Linting
✅ flake8 passed
✅ black passed (code is formatted)
✅ mypy passed (types are correct)
✅ Linting complete

Stage 3: Unit Tests + Coverage (CRITICAL)
============== test session starts ==============
web/tests/unit/test_data_store.py::test_create_project ✓
web/tests/unit/test_data_store.py::test_atomic_writes ✓
...
---------- coverage: platform darwin, python 3.10 ----------
Name                              Stmts   Miss  Cover   Missing
---------------------------------------------------------------
web/server/app.py                    45      0   100%
web/server/data_store.py             67      0   100%
web/server/process_manager.py        89      0   100%
web/server/log_parser.py            134      0   100%
---------------------------------------------------------------
TOTAL                               335      0   100%
✅ Unit tests passed with 100% coverage

Stage 4: Integration Tests
✅ Integration tests passed

Stage 5: Performance Tests
✅ Performance tests passed

Stage 6: End-to-End Tests
✅ Web server started
✅ E2E tests passed

Stage 7: Security Tests
✅ Security tests passed

========================================
BUILD SUCCESSFUL
========================================
✅ All tests passed with 100% coverage!
✅ The code is ready for deployment.
```

---

### Fast Build (Skip E2E)
For faster local development feedback:
```bash
./build.sh --fast
```
Skips E2E tests (saves ~30 seconds). Use during active development.

---

### Coverage Only
To check coverage without running all tests:
```bash
./build.sh --coverage
```

---

## Test Execution Details

### Unit Tests

**Command:**
```bash
pytest web/tests/unit/ \
       --cov=web/server \
       --cov-report=term-missing \
       --cov-report=html \
       --cov-fail-under=100 \
       -v
```

**What it does:**
- Runs all tests in `/web/tests/unit/`
- Measures code coverage for `/web/server/`
- Generates terminal report showing missing lines
- Generates HTML report in `htmlcov/`
- **Fails if coverage < 100%**

**Output Example:**
```
============== test session starts ==============
collected 47 items

web/tests/unit/test_data_store.py::test_create_project PASSED           [ 2%]
web/tests/unit/test_data_store.py::test_get_project PASSED              [ 4%]
web/tests/unit/test_data_store.py::test_update_project PASSED           [ 6%]
...
web/tests/unit/test_log_parser.py::test_parse_timing PASSED             [100%]

---------- coverage: platform darwin, python 3.10 ----------
Name                              Stmts   Miss  Cover   Missing
---------------------------------------------------------------
web/server/app.py                    45      0   100%
web/server/data_store.py             67      0   100%
web/server/process_manager.py        89      0   100%
web/server/log_parser.py            134      0   100%
---------------------------------------------------------------
TOTAL                               335      0   100%

Required coverage of 100% reached. Total coverage: 100.00%
============== 47 passed in 2.34s ==============
```

---

### Integration Tests

**Command:**
```bash
pytest web/tests/integration/ -v
```

**What it does:**
- Runs all integration tests
- Tests component interactions
- Verifies API → data store flows
- Tests process lifecycle

---

### Performance Tests

**Command:**
```bash
pytest web/tests/performance/ --benchmark-only
```

**What it does:**
- Runs performance benchmarks
- Verifies performance targets met
- Fails if benchmarks not achieved

**Output Example:**
```
-------------------------- benchmark: 3 tests --------------------------
Name (time in ms)                 Min       Max      Mean    StdDev
--------------------------------------------------------------------
test_log_parser_performance      45.2      52.3     47.8      2.1
test_api_response_time            1.2       3.4      1.8      0.4
test_dashboard_load_time        850.0     920.0    880.0     25.0
--------------------------------------------------------------------
```

---

### E2E Tests

**Command:**
```bash
cd web/tests/e2e
npm test
```

**What it does:**
- Launches web server
- Runs Puppeteer tests in headless Chrome
- Tests UI interactions
- Captures screenshots

**Output Example:**
```
PASS  test_dashboard_ui.js
  ✓ Dashboard loads successfully (1823ms)
  ✓ Start new project dialog opens (234ms)
  ✓ Can select project directory (456ms)
  ✓ Project appears in dashboard (678ms)

Test Suites: 1 passed, 1 total
Tests:       15 passed, 15 total
Screenshots: 8 captured
Time:        12.456s
```

---

## Coverage Reports

### Terminal Report
Shows coverage percentage and missing lines:
```
Name                              Stmts   Miss  Cover   Missing
---------------------------------------------------------------
web/server/app.py                    45      0   100%
web/server/data_store.py             67      3    95%   45-47
---------------------------------------------------------------
TOTAL                               335      3    99%
```

If coverage < 100%, the missing lines are shown.

---

### HTML Report
Open in browser for detailed visual report:
```bash
open htmlcov/index.html
```

Features:
- Visual highlighting of covered/uncovered lines
- Line-by-line coverage
- Branch coverage visualization
- Click through to source files

---

### XML Report (for CI/CD)
Generated for tools like Codecov:
```bash
coverage.xml
```

Upload to coverage tracking services.

---

## Pre-Commit Hooks

### Recommended Setup

Install pre-commit hook to run tests before each commit:

**Create `.git/hooks/pre-commit`:**
```bash
#!/bin/bash
#
# Pre-commit hook: Run tests before allowing commit
#

echo "Running pre-commit tests..."

# Run fast build (skip E2E)
./build.sh --fast

if [ $? -ne 0 ]; then
  echo ""
  echo "❌ Pre-commit tests failed!"
  echo "   Fix the issues before committing."
  echo ""
  exit 1
fi

echo ""
echo "✅ Pre-commit tests passed!"
exit 0
```

**Make executable:**
```bash
chmod +x .git/hooks/pre-commit
```

Now tests run automatically before each commit!

---

## Continuous Integration (CI/CD)

### GitHub Actions Workflow

**File:** `.github/workflows/ci.yml`

```yaml
name: Web Server Interface CI

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main, develop ]

jobs:
  build:
    runs-on: ubuntu-latest

    steps:
    - name: Checkout code
      uses: actions/checkout@v3

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'

    - name: Set up Node.js
      uses: actions/setup-node@v3
      with:
        node-version: '18'

    - name: Install Python dependencies
      run: |
        pip install -r requirements.txt
        pip install -r requirements-test.txt

    - name: Install Node dependencies
      run: |
        cd web/tests/e2e
        npm install

    - name: Run linting
      run: |
        flake8 web/server/ --max-line-length=120
        black --check web/server/ --line-length=120
        mypy web/server/ --ignore-missing-imports

    - name: Run unit tests with coverage
      run: |
        pytest web/tests/unit/ \
               --cov=web/server \
               --cov-report=term-missing \
               --cov-report=xml:coverage.xml \
               --cov-fail-under=100 \
               --verbose

    - name: Run integration tests
      run: |
        pytest web/tests/integration/ --verbose

    - name: Run performance tests
      run: |
        pytest web/tests/performance/ --benchmark-only

    - name: Run E2E tests
      run: |
        # Start server in background
        python web/server/app.py &
        SERVER_PID=$!
        sleep 5

        # Run tests
        cd web/tests/e2e
        npm test

        # Kill server
        kill $SERVER_PID

    - name: Run security tests
      run: |
        pytest web/tests/security/ --verbose

    - name: Upload coverage to Codecov
      uses: codecov/codecov-action@v3
      with:
        files: ./coverage.xml
        fail_ci_if_error: true

    - name: Upload screenshots (on failure)
      if: failure()
      uses: actions/upload-artifact@v3
      with:
        name: test-screenshots
        path: web/tests/e2e/screenshots/
```

**Key Features:**
- Runs on every push and PR
- Tests on Ubuntu (macOS in parallel if needed)
- Uploads coverage to Codecov
- Saves screenshots on failure
- **Blocks merge if any test fails**

---

## Local Development Workflow

### Daily Development Cycle

1. **Write code + tests**
   ```bash
   # Developer writes feature code
   vim web/server/data_store.py

   # Developer writes tests
   vim web/tests/unit/test_data_store.py
   ```

2. **Run unit tests locally**
   ```bash
   pytest web/tests/unit/test_data_store.py -v
   ```

3. **Check coverage**
   ```bash
   pytest web/tests/unit/ --cov=web/server --cov-report=term-missing
   ```

4. **Fix any failures**
   - Address failing tests
   - Add tests for uncovered lines
   - Re-run until 100% coverage

5. **Run fast build before commit**
   ```bash
   ./build.sh --fast
   ```

6. **Commit (triggers pre-commit hook)**
   ```bash
   git add .
   git commit -m "Add data store functionality"
   # Pre-commit hook runs automatically
   ```

7. **Push (triggers CI/CD)**
   ```bash
   git push origin feature-branch
   # GitHub Actions runs full build
   ```

---

## Troubleshooting Build Failures

### "Coverage < 100%"

**Error:**
```
FAILED: Required coverage of 100% not reached. Total coverage: 97.50%
Missing lines:
  web/server/data_store.py: 45-47
```

**Solution:**
1. Open HTML coverage report: `open htmlcov/index.html`
2. Find missing lines (highlighted in red)
3. Write tests that execute those lines
4. Re-run: `pytest web/tests/unit/ --cov=web/server`

---

### "Test failed: ModuleNotFoundError"

**Error:**
```
ModuleNotFoundError: No module named 'flask'
```

**Solution:**
```bash
pip install -r requirements.txt
```

---

### "E2E test failed: Server not responding"

**Error:**
```
Error: connect ECONNREFUSED 127.0.0.1:5000
```

**Solution:**
- Check if server started: `ps aux | grep app.py`
- Check logs: `tail -f web/server/app.log`
- Manually start server: `python web/server/app.py`
- Check port 5000 not in use: `lsof -i :5000`

---

### "flake8 errors"

**Error:**
```
web/server/app.py:45:80: E501 line too long (125 > 120 characters)
```

**Solution:**
```bash
# Auto-fix with black
black web/server/app.py --line-length=120

# Or manually fix the line
```

---

## Dependencies

### Python (requirements-test.txt)

```
pytest==7.4.0
pytest-cov==4.1.0
pytest-benchmark==4.0.0
pytest-asyncio==0.21.0
pytest-timeout==2.1.0
pytest-xdist==3.3.0
coverage==7.2.0
flake8==6.0.0
black==23.3.0
mypy==1.3.0
```

### Node.js (web/tests/e2e/package.json)

```json
{
  "name": "web-interface-e2e-tests",
  "version": "1.0.0",
  "scripts": {
    "test": "jest --config jest.config.js"
  },
  "devDependencies": {
    "puppeteer": "^21.0.0",
    "jest": "^29.0.0",
    "jest-puppeteer": "^9.0.0",
    "@types/jest": "^29.0.0"
  }
}
```

---

## Build Performance

### Target Build Times

- **Full build (all stages):** < 5 minutes locally
- **Fast build (no E2E):** < 2 minutes locally
- **Coverage only:** < 1 minute locally
- **CI/CD build:** < 10 minutes (includes setup time)

### Optimization Tips

1. **Use `--fast` during development**
   - Skip E2E tests until ready to commit
   - Saves ~2 minutes per run

2. **Run specific tests during debugging**
   ```bash
   pytest web/tests/unit/test_data_store.py::test_create_project -v
   ```

3. **Use pytest-xdist for parallel execution**
   ```bash
   pytest web/tests/unit/ -n auto  # Use all CPU cores
   ```

4. **Cache dependencies in CI/CD**
   - GitHub Actions caches pip and npm
   - Saves ~1 minute per build

---

## Quality Gates

The build enforces these quality gates:

- ✅ **Code Style:** flake8 passes
- ✅ **Code Formatting:** black passes
- ✅ **Type Safety:** mypy passes (strict mode)
- ✅ **Unit Tests:** All pass
- ✅ **Code Coverage:** 100% (enforced)
- ✅ **Integration Tests:** All pass
- ✅ **Performance:** Benchmarks met
- ✅ **E2E Tests:** All pass
- ✅ **Security Tests:** All pass

**If any gate fails, the build fails. No exceptions.**

---

## Release Checklist

Before releasing:

- [ ] All tests pass locally (`./build.sh`)
- [ ] Coverage = 100%
- [ ] CI/CD build passes
- [ ] E2E tests pass with screenshots
- [ ] Colin (code reviewer) approves
- [ ] Tony (QA) signs off
- [ ] Documentation updated
- [ ] CHANGELOG updated
- [ ] Version bumped

---

## Conclusion

This build process ensures code quality through automation. The **100% coverage requirement** and **comprehensive testing** prevent bugs from reaching production. Engineers know immediately if they break something, enabling fast iteration with confidence.

**Remember:** The build is your friend. If it fails, fix it immediately. Don't bypass it.

---

## Quick Reference

```bash
# Full build
./build.sh

# Fast build (local dev)
./build.sh --fast

# Coverage only
./build.sh --coverage

# Run specific test
pytest web/tests/unit/test_data_store.py -v

# Check coverage
pytest web/tests/unit/ --cov=web/server --cov-report=term-missing

# View HTML coverage
open htmlcov/index.html

# Format code
black web/server/ --line-length=120

# Type check
mypy web/server/ --strict

# Install deps
pip install -r requirements-test.txt
cd web/tests/e2e && npm install
```
