# Test Execution Guide - Issue #2 Bug Fixes

**Issue:** #2 - Web Server Interface Bug Fixes
**Test Engineer:** Terry
**Date:** 2025-10-09

---

## Quick Start

Run all bug fix verification tests:

```bash
# 1. Ensure web server is running
python -m src.web_server.app &

# 2. Wait for server startup
sleep 3

# 3. Run integration tests
cd /Users/shanespeering/Dev/dev\ team\ 1a
npm test tests/integration/test_web_ui.js
```

---

## Detailed Setup Instructions

### Prerequisites

1. **Python Environment:**
   ```bash
   # Verify Python 3.8+
   python --version

   # Install dependencies
   pip install -r requirements.txt
   ```

2. **Node.js Environment:**
   ```bash
   # Verify Node.js 14+
   node --version
   npm --version

   # Install test dependencies
   npm install puppeteer jest
   ```

3. **Web Server:**
   ```bash
   # Navigate to project root
   cd /Users/shanespeering/Dev/dev\ team\ 1a

   # Start web server
   python -m src.web_server.app
   ```

   **Expected Output:**
   ```
   * Running on http://localhost:5000
   * Debug mode: on
   ```

### Verify Server is Running

```bash
# Test API health endpoint
curl http://localhost:5000/api/health

# Expected response:
# {"status": "healthy"}
```

---

## Running Tests

### Full Test Suite

Run all integration tests including bug fixes:

```bash
npm test tests/integration/test_web_ui.js
```

**Expected Output:**
```
PASS tests/integration/test_web_ui.js
  SDLC Framework Web Server Interface - Integration Tests
    Bug Fix Verification - Issue #2
      ✓ BUG FIX #1: Dashboard should NOT auto-refresh (10523ms)
      ✓ BUG FIX #1: Manual refresh button works (1245ms)
      ✓ BUG FIX #2: Duration counter updates client-side every second (2345ms)
      ✓ BUG FIX #2: Duration counter freezes when project is killed (5678ms)
      ✓ BUG FIX #3: Log viewer only polls when modal is open with auto-scroll enabled (15234ms)
      ✓ BUG FIX #4: Status badges display correctly (1123ms)
      ✓ BUG FIX #4: Status field exists in project data (891ms)

Test Suites: 1 passed, 1 total
Tests:       7 passed, 7 total
Screenshots: 11 captured
```

### Run Only Bug Fix Tests

```bash
npm test tests/integration/test_web_ui.js -t "Bug Fix Verification"
```

### Run Specific Bug Fix

```bash
# Test auto-refresh fix only
npm test tests/integration/test_web_ui.js -t "BUG FIX #1"

# Test duration counter fix only
npm test tests/integration/test_web_ui.js -t "BUG FIX #2"

# Test log polling fix only
npm test tests/integration/test_web_ui.js -t "BUG FIX #3"

# Test status field fix only
npm test tests/integration/test_web_ui.js -t "BUG FIX #4"
```

### Run with Visible Browser

For debugging or visual verification:

```bash
HEADLESS=false npm test tests/integration/test_web_ui.js
```

**Note:** Browser window will open and you can watch tests execute in real-time.

---

## Test Setup for Full Coverage

Some tests require running projects to execute fully. Follow these steps for complete test coverage:

### Step 1: Start Web Server

```bash
cd /Users/shanespeering/Dev/dev\ team\ 1a
python -m src.web_server.app &
SERVER_PID=$!
echo "Server PID: $SERVER_PID"
sleep 3
```

### Step 2: Start a Test Project

**Option A: Via API (Recommended)**

```bash
curl -X POST http://localhost:5000/api/projects \
  -H "Content-Type: application/json" \
  -d '{
    "path": "/Users/shanespeering/Dev/dev team 1a",
    "git_enabled": false,
    "max_turns": 100
  }'
```

**Expected Response:**
```json
{
  "success": true,
  "project_id": "abc-123-def",
  "pid": 12345,
  "message": "Project started successfully"
}
```

**Option B: Via UI**

1. Open browser: `open http://localhost:5000`
2. Click "Start New Project"
3. Fill in project path: `/Users/shanespeering/Dev/dev team 1a`
4. Set max turns: 100
5. Click "Start Project"

### Step 3: Wait for Project to Start

```bash
# Wait for project to initialize
sleep 5

# Verify project is running
curl http://localhost:5000/api/projects | grep -i "running"
```

### Step 4: Run Tests

```bash
npm test tests/integration/test_web_ui.js
```

### Step 5: Cleanup (Optional)

```bash
# Stop web server
kill $SERVER_PID

# Or if you don't have PID:
pkill -f "python -m src.web_server.app"
```

---

## Test Execution Scenarios

### Scenario 1: No Projects Exist (Empty State)

**Tests Executed:**
- ✅ BUG FIX #1: No auto-refresh (full test)
- ✅ BUG FIX #1: Manual refresh (full test)
- ⚠️ BUG FIX #2: Duration counter (skipped - no running projects)
- ⚠️ BUG FIX #2: Duration freeze (skipped - no running projects)
- ⚠️ BUG FIX #3: Log polling (partial - modal closed only)
- ⚠️ BUG FIX #4: Status badges (partial - no badges to verify)
- ✅ BUG FIX #4: Status field API (full test)

**Coverage:** ~40% (limited)

### Scenario 2: Running Project Exists

**Tests Executed:**
- ✅ BUG FIX #1: No auto-refresh (full test)
- ✅ BUG FIX #1: Manual refresh (full test)
- ✅ BUG FIX #2: Duration counter (full test)
- ✅ BUG FIX #2: Duration freeze (full test - WILL KILL PROJECT)
- ✅ BUG FIX #3: Log polling (full test - all 3 phases)
- ✅ BUG FIX #4: Status badges (full test)
- ✅ BUG FIX #4: Status field API (full test)

**Coverage:** 100% (full)

**Recommended for QA Sign-Off**

---

## Screenshot Verification

After running tests, verify all screenshots were captured:

```bash
# List all bug fix screenshots
ls -lh tests/integration/screenshots/bug-fix-*.png

# Expected files:
# bug-fix-1-no-auto-refresh.png
# bug-fix-1-manual-refresh-works.png
# bug-fix-2-client-side-duration.png
# bug-fix-2-duration-frozen-after-kill.png
# bug-fix-3-conditional-log-polling.png
# bug-fix-4-status-badges.png
# bug-fix-4-status-field-api.png
```

### View Screenshots

```bash
# macOS
open tests/integration/screenshots/bug-fix-*.png

# Linux
xdg-open tests/integration/screenshots/bug-fix-*.png
```

---

## Troubleshooting

### Issue: Server Not Running

**Error:**
```
Error: Failed to navigate to http://localhost:5000
```

**Solution:**
```bash
# Check if server is running
curl http://localhost:5000/api/health

# If not running, start it:
python -m src.web_server.app &
sleep 3
```

### Issue: Port 5000 Already in Use

**Error:**
```
OSError: [Errno 48] Address already in use
```

**Solution:**
```bash
# Find process using port 5000
lsof -ti:5000

# Kill the process
kill -9 $(lsof -ti:5000)

# Start server again
python -m src.web_server.app &
```

### Issue: Tests Timeout

**Error:**
```
TimeoutError: waiting for selector "#project-dialog" failed
```

**Solution:**
```bash
# Increase timeout in test configuration
# OR run with visible browser to debug:
HEADLESS=false npm test tests/integration/test_web_ui.js -t "failing test name"
```

### Issue: No Running Projects (Tests Skipped)

**Warning:**
```
console.log
  No running project to test - skipping duration counter test
```

**Solution:**
Start a test project before running tests (see "Step 2: Start a Test Project" above)

### Issue: Screenshots Not Captured

**Error:**
```
Error: ENOENT: no such file or directory, open 'screenshots/bug-fix-1.png'
```

**Solution:**
```bash
# Create screenshot directory
mkdir -p tests/integration/screenshots

# Re-run tests
npm test tests/integration/test_web_ui.js
```

---

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Integration Tests - Issue #2 Bug Fixes

on:
  push:
    branches: [ main, issue-2-* ]
  pull_request:
    branches: [ main ]

jobs:
  test-bug-fixes:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v2

    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'

    - name: Set up Node.js
      uses: actions/setup-node@v2
      with:
        node-version: '16'

    - name: Install Python dependencies
      run: pip install -r requirements.txt

    - name: Install Node dependencies
      run: npm install

    - name: Start web server
      run: |
        python -m src.web_server.app &
        sleep 5

    - name: Run integration tests
      run: npm test tests/integration/test_web_ui.js -t "Bug Fix Verification"

    - name: Upload screenshots
      uses: actions/upload-artifact@v2
      if: always()
      with:
        name: test-screenshots
        path: tests/integration/screenshots/bug-fix-*.png
```

---

## Test Reporting

### Generate HTML Test Report

```bash
# Run tests with coverage
npm test tests/integration/test_web_ui.js --coverage --coverageReporters=html

# Open report
open coverage/index.html
```

### Generate Screenshot Gallery

```bash
# Create HTML gallery of screenshots
cat > tests/integration/screenshots/index.html << 'EOF'
<!DOCTYPE html>
<html>
<head>
  <title>Issue #2 Bug Fix Screenshots</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 20px; }
    .screenshot { margin: 20px 0; border: 1px solid #ddd; padding: 10px; }
    img { max-width: 100%; border: 1px solid #ccc; }
  </style>
</head>
<body>
  <h1>Issue #2 Bug Fix Verification Screenshots</h1>

  <div class="screenshot">
    <h2>BUG FIX #1: No Auto-Refresh</h2>
    <img src="bug-fix-1-no-auto-refresh.png" />
  </div>

  <div class="screenshot">
    <h2>BUG FIX #1: Manual Refresh Works</h2>
    <img src="bug-fix-1-manual-refresh-works.png" />
  </div>

  <div class="screenshot">
    <h2>BUG FIX #2: Client-Side Duration</h2>
    <img src="bug-fix-2-client-side-duration.png" />
  </div>

  <div class="screenshot">
    <h2>BUG FIX #2: Duration Frozen After Kill</h2>
    <img src="bug-fix-2-duration-frozen-after-kill.png" />
  </div>

  <div class="screenshot">
    <h2>BUG FIX #3: Conditional Log Polling</h2>
    <img src="bug-fix-3-conditional-log-polling.png" />
  </div>

  <div class="screenshot">
    <h2>BUG FIX #4: Status Badges</h2>
    <img src="bug-fix-4-status-badges.png" />
  </div>

  <div class="screenshot">
    <h2>BUG FIX #4: Status Field API</h2>
    <img src="bug-fix-4-status-field-api.png" />
  </div>
</body>
</html>
EOF

# Open gallery
open tests/integration/screenshots/index.html
```

---

## QA Handoff Checklist

Before handing off to Tony (QA Engineer):

- [ ] Web server is running without errors
- [ ] Test project is started and in "running" state
- [ ] All 7 bug fix tests pass
- [ ] All 11 screenshots are captured and visible
- [ ] Screenshots are clear and show expected behavior
- [ ] No console errors or warnings in test output
- [ ] Test coverage document is updated
- [ ] This run guide is complete and accurate

---

## Contact

**Test Engineer:** Terry
**Questions:** See Engineering Manager (Claude)
**Issue Tracker:** `/Users/shanespeering/Dev/dev team 1a/issues/issue-2-web-server-bug-fixes/`

---

**Test Execution Guide Version:** 1.0
**Last Updated:** 2025-10-09
**Status:** Ready for Use
