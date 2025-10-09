# How to Run SDLC Framework Integration Tests

## Quick Start

**IMPORTANT**: The web server must be running BEFORE you run the tests!

### Step 1: Start the Web Server

Open a terminal and run:

```bash
cd "/Users/shanespeering/Dev/dev team 1a"
python -m src.web_server.app
```

You should see output like:
```
INFO:src.web_server.app:Starting web server on port 5000
 * Running on http://0.0.0.0:5000
```

**Keep this terminal open!** The server must stay running while tests execute.

### Step 2: Run the Tests

Open a **NEW terminal** (don't close the server) and run:

```bash
cd "/Users/shanespeering/Dev/dev team 1a/tests/integration"
chmod +x run_tests.sh
./run_tests.sh
```

Or manually:

```bash
cd "/Users/shanespeering/Dev/dev team 1a/tests/integration"
npm install
npm test
```

### Step 3: View Results

After tests complete:

```bash
# View test summary
cat TEST_RESULTS.md

# View screenshots
open screenshots/

# Or on Linux
xdg-open screenshots/
```

---

## Detailed Instructions

### Prerequisites

1. **Python 3.8+** - For web server
2. **Node.js 18+** - For Puppeteer tests
3. **npm** - Comes with Node.js

Check versions:
```bash
python3 --version  # Should be 3.8+
node --version     # Should be v18+
npm --version      # Should be 8+
```

### Installation

#### Install Python Dependencies (if not done)

```bash
cd "/Users/shanespeering/Dev/dev team 1a"
pip install -r requirements.txt
```

#### Install Test Dependencies

```bash
cd "/Users/shanespeering/Dev/dev team 1a/tests/integration"
npm install
```

This installs:
- `puppeteer` (browser automation)
- `jest` (test framework)
- `@types/jest` (TypeScript definitions)

### Running Tests

#### Method 1: Using the Test Runner Script (Recommended)

```bash
cd "/Users/shanespeering/Dev/dev team 1a/tests/integration"
./run_tests.sh
```

This script:
1. ✅ Checks if server is running
2. ✅ Installs dependencies if needed
3. ✅ Runs all tests
4. ✅ Shows summary with screenshot count

#### Method 2: Using npm directly

```bash
cd "/Users/shanespeering/Dev/dev team 1a/tests/integration"
npm test
```

#### Method 3: Run with browser visible (for debugging)

```bash
cd "/Users/shanespeering/Dev/dev team 1a/tests/integration"
./run_tests.sh headed
```

Or:

```bash
HEADLESS=false npm test
```

This shows the Chrome window during tests - very helpful for debugging!

### Understanding Test Output

#### Success Output

```
PASS  test_web_ui.js
  SDLC Framework Web Server Interface - Integration Tests
    API Health and Connectivity
      ✓ GET /api/health returns 200 OK (523 ms)
      ✓ GET /api/projects returns valid JSON array (342 ms)
    Dashboard - Initial Load and Empty State
      ✓ Dashboard loads successfully at root path (1234 ms)
      ...

Test Suites: 1 passed, 1 total
Tests:       37 passed, 37 total
Snapshots:   0 total
Time:        24.123 s
```

#### Failure Output

```
FAIL  test_web_ui.js
  SDLC Framework Web Server Interface - Integration Tests
    API Health and Connectivity
      ✕ GET /api/health returns 200 OK (523 ms)

  ● API Health and Connectivity › GET /api/health returns 200 OK

    expect(received).toBe(expected) // Object.is equality

    Expected: 200
    Received: 500
```

Check the screenshot to see what went wrong!

---

## Common Issues and Solutions

### Issue: "Web server is not running"

**Symptom**:
```
✗ Web server is not running

Please start the web server first:
  cd /Users/shanespeering/Dev/dev team 1a
  python -m src.web_server.app
```

**Solution**:
Open a separate terminal and start the server:
```bash
cd "/Users/shanespeering/Dev/dev team 1a"
python -m src.web_server.app
```

Keep it running while tests execute.

---

### Issue: "command not found: node" or "command not found: npm"

**Symptom**:
```
-bash: node: command not found
```

**Solution**:
Install Node.js from https://nodejs.org/ (v18 LTS recommended)

Or use nvm:
```bash
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
nvm install 18
nvm use 18
```

---

### Issue: "Error: Could not find Chrome"

**Symptom**:
```
Error: Could not find Chrome (ver. 121.0.6167.85)
```

**Solution**:
Puppeteer should download Chrome automatically during `npm install`. Try:

```bash
cd "/Users/shanespeering/Dev/dev team 1a/tests/integration"
rm -rf node_modules
npm install
```

---

### Issue: Tests timeout

**Symptom**:
```
Timeout - Async callback was not invoked within the 60000 ms timeout
```

**Solution**:

1. Check server is responding:
   ```bash
   curl http://localhost:5000/api/health
   ```

2. Increase timeout in `jest.config.js`:
   ```javascript
   testTimeout: 120000  // 2 minutes
   ```

3. Run with browser visible to see what's happening:
   ```bash
   HEADLESS=false npm test
   ```

---

### Issue: Port 5000 already in use

**Symptom**:
```
Address already in use: 5000
```

**Solution**:

1. Find what's using port 5000:
   ```bash
   lsof -i :5000
   ```

2. Kill the process:
   ```bash
   kill -9 <PID>
   ```

3. Or change the port:
   ```bash
   PORT=8000 python -m src.web_server.app
   ```

   Then run tests with:
   ```bash
   BASE_URL=http://localhost:8000 npm test
   ```

---

### Issue: Screenshots are empty or black

**Symptom**:
Screenshots in `screenshots/` folder are blank or all black.

**Solution**:

1. Run with browser visible:
   ```bash
   HEADLESS=false npm test
   ```

2. Check if page is loading correctly:
   - Open http://localhost:5000 in your browser
   - Verify it loads properly

3. Clear screenshot cache:
   ```bash
   rm -rf screenshots/*.png
   npm test
   ```

---

## Advanced Usage

### Run Specific Test Suite

```bash
npx jest --testNamePattern="Dashboard"
```

### Run Single Test

```bash
npx jest --testNamePattern="Dashboard loads successfully"
```

### Re-run Failed Tests Only

```bash
npx jest --onlyFailures
```

### Generate Coverage Report

```bash
npx jest --coverage
```

### Run Tests in Watch Mode

```bash
npx jest --watch
```

(Tests re-run when files change)

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `BASE_URL` | `http://localhost:5000` | Web server URL |
| `HEADLESS` | `true` | Run browser in headless mode |
| `DEBUG` | `false` | Enable debug logging |

Example:
```bash
BASE_URL=http://localhost:8080 HEADLESS=false npm test
```

---

## CI/CD Integration

### GitHub Actions

Create `.github/workflows/integration-tests.yml`:

```yaml
name: Integration Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install Python dependencies
        run: |
          pip install -r requirements.txt

      - name: Set up Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'

      - name: Start web server
        run: |
          python -m src.web_server.app &
          sleep 5

      - name: Install test dependencies
        run: |
          cd tests/integration
          npm install

      - name: Run integration tests
        run: |
          cd tests/integration
          npm test

      - name: Upload screenshots
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: test-screenshots
          path: tests/integration/screenshots/
```

---

## Troubleshooting Checklist

Before asking for help, check:

- [ ] Web server is running: `curl http://localhost:5000/api/health`
- [ ] Node.js is installed: `node --version`
- [ ] Dependencies installed: `ls node_modules/puppeteer`
- [ ] Port 5000 is available: `lsof -i :5000`
- [ ] No firewall blocking localhost
- [ ] Screenshots directory exists: `ls screenshots/`
- [ ] Tried running with browser visible: `HEADLESS=false npm test`

---

## Getting Help

### Check Logs

1. **Server logs**: Check terminal where server is running
2. **Test output**: Scroll up in test terminal
3. **Browser console**: Run with `HEADLESS=false` and check browser console

### Debug Mode

Run tests step-by-step with browser visible:

```bash
HEADLESS=false npm test -- --verbose
```

Watch what the browser does at each step.

### Screenshots

Every test captures a screenshot. If a test fails, check the corresponding screenshot to see the actual state vs. expected state.

---

## What to Commit to Git

**DO COMMIT**:
- ✅ `package.json`
- ✅ `jest.config.js`
- ✅ `test_web_ui.js`
- ✅ `README.md`
- ✅ `INSTRUCTIONS.md`
- ✅ `run_tests.sh`
- ✅ `screenshots/*.png` (as evidence)

**DON'T COMMIT**:
- ❌ `node_modules/`
- ❌ `npm-debug.log`
- ❌ `.DS_Store`

The `.gitignore` file handles this automatically.

---

## Next Steps After Tests Pass

1. ✅ Review `TEST_RESULTS.md`
2. ✅ Check all screenshots in `screenshots/`
3. ✅ Commit test files to Git
4. ✅ Hand off to Tony for QA sign-off
5. ✅ Have Cowboy run `npm run build` to verify TypeScript compilation

---

## Questions?

**Terry** - Test Engineer
SDLC Framework Team

For issues with tests, check:
1. This INSTRUCTIONS.md file
2. README.md for test documentation
3. TEST_RESULTS.md for expected results
4. Screenshots for visual evidence

Happy Testing! 🚀
