# Sub-Issue 5.1: Integration Testing and Documentation

**Parent Issue:** #1 - Web Server Interface
**Phase:** 5 - Testing and Polish
**Estimated Time:** 3 Claude hours
**Assigned To:** Terry (Test Engineer) and Developer

## Description

Create comprehensive integration tests for the entire web interface, covering the full lifecycle from starting a project through completion. Write Puppeteer tests for UI interactions, API tests for backend endpoints, and create deployment documentation for production use.

## Technical requirements

### Integration test scenarios

**1. Full project lifecycle test**
- Create test project directory with requirements
- Start web server
- Launch project via UI
- Verify project appears in dashboard
- Monitor until completion
- Verify final status and timing data
- Clean up test artifacts

**2. Multi-project concurrency test**
- Launch 5 projects simultaneously
- Verify all appear in dashboard
- Verify no process conflicts
- Verify all complete successfully
- Verify no resource leaks

**3. Process termination test**
- Launch project
- Kill it mid-execution
- Verify process terminates
- Verify no orphaned processes
- Verify status updates correctly

**4. Server restart resilience test**
- Launch project
- Restart web server
- Verify project still tracked
- Verify logs still accessible
- Verify can still kill process

**5. Error handling test**
- Launch project with invalid requirements
- Verify error status
- Verify error message in logs
- Verify system remains stable

### Puppeteer UI tests

```javascript
// test_dashboard_ui.js
const puppeteer = require('puppeteer');

describe('Web Interface UI Tests', () => {
  let browser, page;

  beforeAll(async () => {
    browser = await puppeteer.launch({ headless: true });
    page = await browser.newPage();
    await page.goto('http://localhost:5000');
  });

  afterAll(async () => {
    await browser.close();
  });

  test('Dashboard loads successfully', async () => {
    await page.waitForSelector('h1');
    const title = await page.$eval('h1', el => el.textContent);
    expect(title).toContain('SDLC Framework Manager');
  });

  test('Start new project dialog opens', async () => {
    await page.click('button[data-action="start-project"]');
    await page.waitForSelector('.project-dialog');
    const dialog = await page.$('.project-dialog');
    expect(dialog).toBeTruthy();
  });

  test('Can select project directory', async () => {
    // Mock file picker
    await page.evaluate(() => {
      document.querySelector('input[name="project-path"]').value = '/test/project';
    });
    const value = await page.$eval('input[name="project-path"]', el => el.value);
    expect(value).toBe('/test/project');
  });

  test('Git detection runs automatically', async () => {
    await page.waitForSelector('.git-status');
    const status = await page.$eval('.git-status', el => el.textContent);
    expect(status).toMatch(/Git Repository: (Yes|No)/);
  });

  test('Can start project', async () => {
    await page.type('input[name="max-turns"]', '200');
    await page.click('button[data-action="start"]');
    await page.waitForSelector('.project-row', { timeout: 5000 });
    const row = await page.$('.project-row');
    expect(row).toBeTruthy();
  });

  test('Project appears in dashboard', async () => {
    const projectName = await page.$eval('.project-row .project-name', el => el.textContent);
    expect(projectName).toBe('test-project');
  });

  test('Status updates in real-time', async () => {
    await page.waitForFunction(
      () => document.querySelector('.project-status').textContent === 'Running',
      { timeout: 10000 }
    );
    const status = await page.$eval('.project-status', el => el.textContent);
    expect(status).toBe('Running');
  });

  test('Can view logs', async () => {
    await page.click('button[data-action="view-logs"]');
    await page.waitForSelector('.log-viewer');
    const viewer = await page.$('.log-viewer');
    expect(viewer).toBeTruthy();
  });

  test('Logs have syntax highlighting', async () => {
    const markers = await page.$$('.marker-phase, .marker-agent, .marker-timing');
    expect(markers.length).toBeGreaterThan(0);
  });

  test('Can close log viewer', async () => {
    await page.click('button[data-action="close-logs"]');
    await page.waitForSelector('.log-viewer', { hidden: true });
    const viewer = await page.$('.log-viewer');
    expect(viewer).toBeFalsy();
  });

  test('Can expand timing breakdown', async () => {
    await page.click('.project-row');
    await page.waitForSelector('.timing-breakdown');
    const breakdown = await page.$('.timing-breakdown');
    expect(breakdown).toBeTruthy();
  });

  test('Timing data is displayed', async () => {
    const agentTable = await page.$('.timing-agents table');
    const phaseTable = await page.$('.timing-phases table');
    expect(agentTable).toBeTruthy();
    expect(phaseTable).toBeTruthy();
  });

  test('Can kill running project', async () => {
    await page.click('button[data-action="kill"]');
    await page.waitForSelector('.confirm-dialog');
    await page.click('button[data-action="confirm"]');
    await page.waitForFunction(
      () => document.querySelector('.project-status').textContent === 'Killed',
      { timeout: 10000 }
    );
    const status = await page.$eval('.project-status', el => el.textContent);
    expect(status).toBe('Killed');
  });

  test('Manual refresh updates dashboard', async () => {
    await page.click('button[data-action="refresh"]');
    await page.waitForSelector('.loading-indicator', { hidden: true });
    // Dashboard should have updated
  });

  test('Filter by status works', async () => {
    await page.select('select[name="status-filter"]', 'complete');
    await page.waitForTimeout(500);
    const rows = await page.$$('.project-row');
    // Verify only complete projects shown
  });

  test('Screenshot - Dashboard with projects', async () => {
    await page.screenshot({
      path: 'screenshots/dashboard-with-projects.png',
      fullPage: true
    });
  });

  test('Screenshot - Expanded timing breakdown', async () => {
    await page.click('.project-row');
    await page.waitForSelector('.timing-breakdown');
    await page.screenshot({
      path: 'screenshots/timing-breakdown.png',
      fullPage: true
    });
  });

  test('Screenshot - Log viewer', async () => {
    await page.click('button[data-action="view-logs"]');
    await page.waitForSelector('.log-viewer');
    await page.screenshot({
      path: 'screenshots/log-viewer.png',
      fullPage: true
    });
  });
});
```

### API integration tests

```python
# test_api_integration.py
import pytest
import requests
import time

BASE_URL = "http://localhost:5000"

def test_api_health():
    response = requests.get(f"{BASE_URL}/api/health")
    assert response.status_code == 200

def test_list_projects_empty():
    response = requests.get(f"{BASE_URL}/api/projects")
    assert response.status_code == 200
    assert response.json() == []

def test_create_project():
    payload = {
        "path": "/test/project",
        "git_enabled": True,
        "max_turns": 200
    }
    response = requests.post(f"{BASE_URL}/api/projects", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["status"] == "starting"
    return data["id"]

def test_get_project(project_id):
    response = requests.get(f"{BASE_URL}/api/projects/{project_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == project_id
    assert data["status"] in ["starting", "running", "complete", "error"]

def test_get_project_logs(project_id):
    response = requests.get(f"{BASE_URL}/api/projects/{project_id}/logs")
    assert response.status_code == 200
    data = response.json()
    assert "logs" in data
    assert isinstance(data["logs"], str)

def test_get_project_timing(project_id):
    response = requests.get(f"{BASE_URL}/api/projects/{project_id}/timing")
    assert response.status_code == 200
    data = response.json()
    assert "total_time_ms" in data
    assert "agents" in data
    assert "phases" in data

def test_kill_project(project_id):
    response = requests.delete(f"{BASE_URL}/api/projects/{project_id}")
    assert response.status_code == 200
    # Wait for kill to take effect
    time.sleep(2)
    # Verify status changed
    response = requests.get(f"{BASE_URL}/api/projects/{project_id}")
    data = response.json()
    assert data["status"] == "killed"

def test_concurrent_projects():
    project_ids = []
    for i in range(5):
        payload = {
            "path": f"/test/project-{i}",
            "git_enabled": True,
            "max_turns": 200
        }
        response = requests.post(f"{BASE_URL}/api/projects", json=payload)
        assert response.status_code == 201
        project_ids.append(response.json()["id"])

    # Verify all projects tracked
    response = requests.get(f"{BASE_URL}/api/projects")
    projects = response.json()
    assert len(projects) >= 5

    # Clean up
    for pid in project_ids:
        requests.delete(f"{BASE_URL}/api/projects/{pid}")
```

### Performance tests

```python
# test_performance.py
import pytest
import time
import requests

def test_dashboard_load_time():
    start = time.time()
    response = requests.get("http://localhost:5000")
    duration = time.time() - start
    assert response.status_code == 200
    assert duration < 2.0  # Under 2 seconds

def test_api_response_time():
    start = time.time()
    response = requests.get("http://localhost:5000/api/projects")
    duration = time.time() - start
    assert response.status_code == 200
    assert duration < 0.2  # Under 200ms

def test_log_parsing_performance():
    # Create large log file (100MB)
    large_log = "Test log line\n" * 5000000
    with open("/tmp/large_test.log", "w") as f:
        f.write(large_log)

    # Time log parsing
    from web.server.log_parser import LogParser
    parser = LogParser("/tmp/large_test.log")

    start = time.time()
    result = parser.parse()
    duration = time.time() - start

    assert duration < 0.1  # Under 100ms
```

## Documentation to create

### 1. Installation Guide
**File:** `/web/docs/INSTALLATION.md`

```markdown
# Installation Guide

## Prerequisites
- Python 3.10+
- Node.js 16+ (for Puppeteer tests)
- pip and npm

## Installation Steps

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Install Node.js dependencies (for testing):
   ```bash
   cd web/tests
   npm install
   ```

3. Create data directory:
   ```bash
   mkdir -p data logs
   ```

4. Start web server:
   ```bash
   python web/server/app.py
   ```

5. Open browser to http://localhost:5000

## Configuration

Environment variables:
- `PORT` - Web server port (default: 5000)
- `HOST` - Bind address (default: localhost)
- `DATA_DIR` - Process data directory (default: ./data)
- `LOGS_DIR` - Log files directory (default: ./logs)
```

### 2. User Guide
**File:** `/web/docs/USER_GUIDE.md`

```markdown
# User Guide

## Starting a Project

1. Click "Start New Project" button
2. Select project directory containing `/requirements/` folder
3. System auto-detects Git status
4. Set turn allocation (recommended: 200-400)
5. Click "Start" to launch

## Monitoring Projects

Dashboard updates every 5 seconds showing:
- Project status (Running/Complete/Error/Killed)
- Current SDLC phase
- Turn usage
- Elapsed time

## Viewing Logs

Click "View Logs" to open log viewer with:
- Syntax highlighted logs
- Auto-scroll for running projects
- Search and filter functionality

## Timing Breakdown

Click project row to expand timing details:
- Time spent by each agent
- Time spent in each phase
- Turn optimization recommendations

## Killing Projects

Click "Kill" button to terminate a running project.
Confirm action in dialog.
```

### 3. API Documentation
**File:** `/web/docs/API.md`

```markdown
# API Documentation

Base URL: `http://localhost:5000/api`

## Endpoints

### GET /api/projects
List all tracked projects.

**Response:**
```json
[
  {
    "id": "uuid",
    "name": "my-project",
    "status": "running",
    "phase": "Development",
    "turns_used": 120,
    "turns_allocated": 200,
    "elapsed_ms": 900000
  }
]
```

### POST /api/projects
Create and launch new project.

**Request:**
```json
{
  "path": "/path/to/project",
  "git_enabled": true,
  "max_turns": 200
}
```

**Response:**
```json
{
  "id": "uuid",
  "status": "starting"
}
```

### GET /api/projects/{id}
Get project details.

### DELETE /api/projects/{id}
Kill running project.

### GET /api/projects/{id}/logs
Get project logs.

### GET /api/projects/{id}/timing
Get timing breakdown.
```

## Success criteria

- [ ] All Puppeteer UI tests pass
- [ ] All API integration tests pass
- [ ] All performance tests pass
- [ ] Full lifecycle test completes successfully
- [ ] Multi-project concurrency test passes (5 projects)
- [ ] Process termination test leaves no orphans
- [ ] Server restart resilience test passes
- [ ] Error handling test doesn't crash system
- [ ] Dashboard loads in under 2 seconds
- [ ] API responds in under 200ms
- [ ] Log parsing handles 100MB in under 100ms
- [ ] Installation guide is complete and accurate
- [ ] User guide covers all features
- [ ] API documentation matches implementation
- [ ] Screenshots captured for all major UI states
- [ ] Test coverage above 80%
- [ ] No memory leaks in long-running tests
- [ ] All tests run in CI/CD pipeline
- [ ] Deployment documentation complete

## Testing notes

This sub-issue is primarily for Terry (Test Engineer) to:
1. Write comprehensive test suites
2. Run tests and capture results
3. Take screenshots of all UI states
4. Document test procedures
5. Create test fixtures and mocks
6. Set up CI/CD integration

Developer support needed for:
- Fixing bugs found during testing
- Performance optimizations if needed
- API endpoint corrections

## Dependencies

All previous sub-issues must be complete:
- 1.1, 1.2, 1.3 (Foundation)
- 2.1, 2.2 (Core Interface)
- 3.1, 3.2, 3.3 (Log Integration)
- 4.1 (Timing Display)

## Files to create/modify

**Create:**
- `/web/tests/test_dashboard_ui.js` - Puppeteer UI tests
- `/web/tests/test_api_integration.py` - API integration tests
- `/web/tests/test_performance.py` - Performance tests
- `/web/tests/test_full_lifecycle.py` - End-to-end test
- `/web/docs/INSTALLATION.md` - Installation guide
- `/web/docs/USER_GUIDE.md` - User guide
- `/web/docs/API.md` - API documentation
- `/screenshots/` - UI screenshots
- `/web/tests/package.json` - Node dependencies for Puppeteer

**Modify:**
- None

## Notes

- This is the final validation before release
- All tests must pass with screenshots as proof
- Documentation is critical for users
- Focus on real-world usage scenarios
- Performance benchmarks establish baseline
- CI/CD integration ensures ongoing quality
