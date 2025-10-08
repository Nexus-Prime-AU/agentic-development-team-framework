# Test Framework Strategy - Web Server Interface

**Issue:** #1 - Web Server Interface for SDLC Framework
**Created:** 2025-10-08
**Lead Developer:** Cowboy

## Overview

This document defines the comprehensive testing strategy for the Web Server Interface project. **100% code coverage is MANDATORY** for all production code. The build process MUST fail if any test fails or coverage falls below 100%.

---

## Testing Layers

### 1. Unit Testing

**Framework:** `pytest` (Python standard for this project)

**Scope:**
- Individual functions and classes
- Pure business logic
- Data transformations
- Utility functions
- Error handling paths

**Coverage Target:** 100% (enforced by build)

**Key Areas:**
- `/web/server/data_store.py` - All CRUD operations, atomic writes, file locking
- `/web/server/process_manager.py` - Process launching, killing, validation
- `/web/server/log_parser.py` - All regex patterns, edge cases, performance
- `/web/server/app.py` - All API endpoints, request validation, error responses
- All utility modules

**Test Organization:**
```
/web/tests/unit/
  test_data_store.py
  test_process_manager.py
  test_log_parser.py
  test_api_endpoints.py
  test_validation.py
```

**Naming Convention:**
- Test files: `test_<module_name>.py`
- Test functions: `test_<function_name>_<scenario>()`
- Example: `test_create_project_success()`, `test_create_project_invalid_path()`

**Required Test Categories:**
- ✅ Happy path (normal execution)
- ✅ Edge cases (boundary conditions)
- ✅ Error cases (invalid input, failures)
- ✅ Performance cases (large files, many processes)
- ✅ Concurrency cases (multiple threads/processes)

---

### 2. Integration Testing

**Framework:** `pytest` with real components

**Scope:**
- Component interactions
- API endpoint to database flows
- Process manager + data store integration
- Log parser + file system integration
- Full request/response cycles

**Coverage Target:** All integration points covered

**Key Scenarios:**
- API endpoint calls data store correctly
- Process manager updates data store on launch/kill
- Log parser reads actual log files
- Web server serves static files correctly
- Multiple components working together

**Test Organization:**
```
/web/tests/integration/
  test_api_integration.py
  test_process_lifecycle.py
  test_log_parsing_integration.py
  test_server_startup.py
```

**Critical Integration Tests:**
1. **Full Project Lifecycle**
   - Start project via API → Process launches → PID tracked → Logs written → Can kill
2. **Data Persistence**
   - Create project → Restart server → Project still tracked
3. **Concurrent Operations**
   - Launch 5 projects simultaneously → All tracked correctly
4. **Log Parsing Chain**
   - Framework writes logs → Parser reads → API returns correct data

---

### 3. End-to-End Testing

**Framework:** `pytest` for backend + `Puppeteer` (Node.js) for UI

**Scope:**
- Complete user journeys
- UI interactions
- Browser behavior
- Visual rendering
- Real-world scenarios

**Coverage Target:** All user stories tested

**Puppeteer Setup:**
```json
{
  "name": "web-interface-tests",
  "version": "1.0.0",
  "dependencies": {
    "puppeteer": "^21.0.0",
    "jest": "^29.0.0",
    "jest-puppeteer": "^9.0.0"
  }
}
```

**Test Organization:**
```
/web/tests/e2e/
  test_dashboard_ui.js
  test_project_start_dialog.js
  test_log_viewer.js
  test_timing_display.js
  test_full_user_journey.js
```

**Key E2E Scenarios:**
1. **New User Flow**
   - Open dashboard → See empty state → Click Start Project → Fill form → Launch → Monitor → View logs → Kill
2. **Multi-Project Management**
   - Launch 3 projects → Monitor all → Expand timing → Kill one → View completed
3. **Error Recovery**
   - Launch invalid project → See error → Fix → Retry successfully

**Screenshot Requirements:**
- Every UI state must have a screenshot
- Screenshots prove visual correctness
- Stored in `/web/tests/screenshots/`
- Compared for visual regression

---

### 4. Performance Testing

**Framework:** `pytest-benchmark` + custom timing code

**Scope:**
- API response times
- Log parsing speed
- Dashboard load times
- Concurrent request handling
- Memory usage

**Performance Targets:**
- Dashboard loads: < 2 seconds
- API response: < 200ms (empty state)
- Log parsing (100MB): < 100ms
- 10 concurrent projects: No degradation

**Test Organization:**
```
/web/tests/performance/
  test_api_performance.py
  test_log_parsing_performance.py
  test_dashboard_load_time.py
  test_concurrent_load.py
```

**Benchmark Tests:**
```python
def test_log_parser_performance(benchmark):
    """Log parser must handle 100MB in under 100ms"""
    large_log = create_large_log_file(size_mb=100)
    parser = LogParser(large_log)

    result = benchmark(parser.parse)

    assert benchmark.stats['mean'] < 0.1  # 100ms
```

**Memory Profiling:**
- Track memory usage for long-running tests
- Detect memory leaks
- Verify garbage collection works
- Use `memory_profiler` library

---

### 5. Security Testing

**Framework:** `pytest` + security-specific tools

**Scope:**
- Input validation
- Path traversal prevention
- Process injection prevention
- File permission handling
- Port binding security

**Security Test Cases:**
1. **Path Traversal**
   - Attempt `../../etc/passwd` in project path
   - Verify rejection
2. **Command Injection**
   - Try shell metacharacters in paths
   - Verify sanitization
3. **Process Isolation**
   - Kill one process doesn't affect others
   - No privilege escalation
4. **File Access**
   - Cannot read files outside project directories
   - Proper permission checks

**Test Organization:**
```
/web/tests/security/
  test_path_validation.py
  test_input_sanitization.py
  test_process_isolation.py
  test_file_permissions.py
```

---

## Coverage Requirements

### 100% Coverage Enforcement

**Tools:**
- `pytest-cov` for coverage measurement
- `coverage.py` for detailed reports

**Build Command:**
```bash
pytest --cov=web/server \
       --cov-report=term-missing \
       --cov-report=html \
       --cov-fail-under=100 \
       --strict-markers \
       -v
```

**Coverage Configuration (.coveragerc):**
```ini
[run]
source = web/server
omit =
    */tests/*
    */__pycache__/*
    */venv/*

[report]
precision = 2
show_missing = True
skip_covered = False

[html]
directory = htmlcov
```

**What Must Be Covered:**
- ✅ All functions (100%)
- ✅ All classes (100%)
- ✅ All branches (if/else paths) (100%)
- ✅ All exception handlers (100%)
- ✅ All edge cases (100%)

**Exclusions (NONE):**
- No code can be excluded from coverage
- If code exists, it must be tested
- Remove unused code rather than excluding it

**Reporting:**
- Terminal output shows missing lines
- HTML report generated for detailed analysis
- CI/CD pipeline fails if < 100%

---

## Test Execution

### Local Development

**Run all tests:**
```bash
pytest web/tests/ -v
```

**Run with coverage:**
```bash
pytest web/tests/ --cov=web/server --cov-report=term-missing --cov-fail-under=100
```

**Run specific test file:**
```bash
pytest web/tests/unit/test_data_store.py -v
```

**Run specific test:**
```bash
pytest web/tests/unit/test_data_store.py::test_create_project_success -v
```

**Run performance tests:**
```bash
pytest web/tests/performance/ --benchmark-only
```

**Run E2E tests:**
```bash
cd web/tests/e2e
npm test
```

### Pre-Commit Checks

**Recommended pre-commit hook:**
```bash
#!/bin/bash
# .git/hooks/pre-commit

echo "Running tests..."
pytest web/tests/unit/ web/tests/integration/ --cov=web/server --cov-fail-under=100 -q

if [ $? -ne 0 ]; then
    echo "❌ Tests failed or coverage < 100%. Commit rejected."
    exit 1
fi

echo "✅ All tests passed with 100% coverage"
exit 0
```

---

## Build Integration

### Build Script (build.sh)

```bash
#!/bin/bash
set -e  # Exit on any error

echo "=========================================="
echo "Building Web Server Interface"
echo "=========================================="

# Step 1: Install dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

echo "Installing Node dependencies..."
cd web/tests/e2e
npm install
cd ../../..

# Step 2: Run linting
echo "Running code linting..."
flake8 web/server/ --max-line-length=120
black --check web/server/
mypy web/server/ --strict

# Step 3: Run unit tests with coverage
echo "Running unit tests..."
pytest web/tests/unit/ \
       --cov=web/server \
       --cov-report=term-missing \
       --cov-report=html \
       --cov-fail-under=100 \
       -v

# Step 4: Run integration tests
echo "Running integration tests..."
pytest web/tests/integration/ -v

# Step 5: Run performance tests
echo "Running performance tests..."
pytest web/tests/performance/ --benchmark-only

# Step 6: Run E2E tests
echo "Running E2E tests..."
cd web/tests/e2e
npm test
cd ../../..

# Step 7: Security checks
echo "Running security tests..."
pytest web/tests/security/ -v

echo "=========================================="
echo "✅ Build successful! All tests passed."
echo "=========================================="
```

**Make executable:**
```bash
chmod +x build.sh
```

### Continuous Integration (GitHub Actions Example)

```yaml
name: CI

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v3

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'

    - name: Set up Node.js
      uses: actions/setup-node@v3
      with:
        node-version: '18'

    - name: Install Python dependencies
      run: pip install -r requirements.txt

    - name: Install Node dependencies
      run: |
        cd web/tests/e2e
        npm install

    - name: Run unit tests with coverage
      run: |
        pytest web/tests/unit/ \
               --cov=web/server \
               --cov-report=term-missing \
               --cov-fail-under=100 \
               -v

    - name: Run integration tests
      run: pytest web/tests/integration/ -v

    - name: Run E2E tests
      run: |
        cd web/tests/e2e
        npm test

    - name: Upload coverage reports
      uses: codecov/codecov-action@v3
      with:
        files: ./coverage.xml
```

---

## Test Data Management

### Fixtures and Mocks

**Pytest Fixtures:**
```python
# conftest.py
import pytest
from pathlib import Path
import tempfile

@pytest.fixture
def temp_data_dir():
    """Temporary directory for test data"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)

@pytest.fixture
def mock_log_file(temp_data_dir):
    """Mock SDLC log file with known content"""
    log_path = temp_data_dir / "test.log"
    log_path.write_text("""
2025-10-08 10:30:00.000 [PHASE] Requirements
2025-10-08 10:30:01.000 [AGENT] Tanya
2025-10-08 10:32:00.000 [TIMING] agent=Tanya task="Create PRD" duration_ms=120000
2025-10-08 10:32:01.000 [PHASE] Complete
2025-10-08 10:32:02.000 [COMPLETE] SDLC finished
    """.strip())
    return log_path

@pytest.fixture
def mock_process_data():
    """Mock process metadata"""
    return {
        "id": "test-uuid-1234",
        "name": "test-project",
        "path": "/tmp/test-project",
        "pid": 12345,
        "git_enabled": True,
        "max_turns": 200,
        "status": "running"
    }
```

**Mock SDLC Process:**
```python
@pytest.fixture
def mock_sdlc_process():
    """Mock SDLC process for testing (uses sleep instead of real SDLC)"""
    import subprocess

    process = subprocess.Popen(
        ["sleep", "60"],  # Simple process to test with
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    yield process

    # Cleanup
    try:
        process.kill()
        process.wait(timeout=5)
    except:
        pass
```

---

## Test Documentation

### Test Case Template

```python
def test_<function>_<scenario>():
    """
    Test that <function> <expected behavior> when <condition>.

    Given: <initial state>
    When: <action taken>
    Then: <expected result>

    Coverage: This tests <specific code path/branch>
    """
    # Arrange
    # ... setup code

    # Act
    # ... execute function

    # Assert
    # ... verify results
```

### Example Test Cases

```python
def test_data_store_creates_project_with_valid_data():
    """
    Test that DataStore.create_project() successfully creates a project
    when given valid project data.

    Given: A DataStore instance with empty projects.json
    When: create_project() is called with valid data
    Then: Project is created, assigned UUID, and saved to disk

    Coverage: Happy path for project creation
    """
    # Arrange
    data_store = DataStore(temp_dir / "processes.json")
    project_data = {
        "name": "test-project",
        "path": "/tmp/test",
        "git_enabled": True,
        "max_turns": 200
    }

    # Act
    project_id = data_store.create_project(project_data)

    # Assert
    assert project_id is not None
    assert len(project_id) == 36  # UUID length

    saved_project = data_store.get_project(project_id)
    assert saved_project["name"] == "test-project"
    assert saved_project["status"] == "running"


def test_data_store_handles_concurrent_writes():
    """
    Test that DataStore handles concurrent writes without corruption.

    Given: Multiple threads writing to DataStore simultaneously
    When: Threads create projects concurrently
    Then: All projects saved correctly, no data corruption

    Coverage: File locking and atomic writes under concurrent access
    """
    # Arrange
    data_store = DataStore(temp_dir / "processes.json")
    import threading

    def create_project(num):
        data_store.create_project({"name": f"project-{num}"})

    # Act
    threads = [threading.Thread(target=create_project, args=(i,))
               for i in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # Assert
    projects = data_store.get_all_projects()
    assert len(projects) == 10
    assert len(set(p["id"] for p in projects)) == 10  # All unique IDs
```

---

## Test Execution Schedule

### During Development
- **Developer writes feature** → **Developer writes tests** → **Tests pass with 100% coverage**
- No feature is complete without tests
- Tests written alongside code, not after

### Before Commit
- Run unit tests + coverage check
- Fix any failures immediately
- Verify coverage = 100%

### Before Pull Request
- Run full test suite (unit + integration + E2E)
- All tests must pass
- Coverage must be 100%
- Screenshots captured for UI changes

### In CI/CD Pipeline
- Every push triggers full test suite
- PR cannot merge unless all tests pass
- Coverage report uploaded to Codecov

---

## Responsibilities

### Developer
- Write unit tests for all backend code (100% coverage)
- Write integration tests for component interactions
- Fix any test failures
- Ensure build passes before committing

### Fiona (UI Developer)
- Write E2E tests for all UI components
- Capture screenshots of all UI states
- Test cross-browser compatibility
- Ensure accessibility standards met

### Terry (Test Engineer)
- Review all tests for completeness
- Write additional edge case tests
- Run full test suite and provide evidence
- Create test reports with screenshots
- Set up CI/CD pipeline
- Monitor test execution times

### Colin (Code Reviewer)
- Verify test quality during code review
- Check for missing test cases
- Ensure 100% coverage maintained
- Validate test assertions are meaningful

---

## Success Criteria

This test framework is successful when:

- ✅ 100% code coverage achieved and maintained
- ✅ Build fails if any test fails
- ✅ Build fails if coverage < 100%
- ✅ All engineers write tests as they code
- ✅ Test suite runs in under 5 minutes locally
- ✅ CI/CD pipeline catches all failures
- ✅ Zero production bugs escape testing
- ✅ Tests serve as living documentation
- ✅ Refactoring is safe (tests catch regressions)

---

## Tools and Dependencies

**Python Testing Stack:**
```
pytest==7.4.0
pytest-cov==4.1.0
pytest-benchmark==4.0.0
pytest-asyncio==0.21.0
pytest-timeout==2.1.0
pytest-xdist==3.3.0  # Parallel test execution
coverage==7.2.0
flake8==6.0.0
black==23.3.0
mypy==1.3.0
memory_profiler==0.61.0
```

**Node.js Testing Stack:**
```json
{
  "puppeteer": "^21.0.0",
  "jest": "^29.0.0",
  "jest-puppeteer": "^9.0.0",
  "@types/jest": "^29.0.0",
  "ts-jest": "^29.0.0"
}
```

**Installation:**
```bash
# Python
pip install -r requirements-test.txt

# Node.js
cd web/tests/e2e
npm install
```

---

## Conclusion

This test framework ensures the Web Server Interface is production-ready with **100% code coverage** and comprehensive testing at all layers. The build process enforces quality through automated checks, and all engineers are responsible for maintaining test coverage as they develop.

**Remember:** Code without tests is broken by design. Tests are not optional—they are part of the feature implementation.
