# Engineering Tasks: Web Server Interface Bug Fixes

**Issue:** #2
**PRD Version:** 1.0
**Created:** 2025-10-09
**Lead Engineer:** Cowboy
**Working Directory:** `/Users/shanespeering/Dev/dev team 1a`

---

## Executive Summary

This document breaks down the PRD for Issue #2 (Web Server Interface Bug Fixes) into specific, actionable engineering tasks. The work addresses four critical bugs that are currently blocking proper functionality and degrading user experience.

**Total Estimated Time:** 8-10 hours (Claude real time)

---

## Task Breakdown

### Phase 1: Backend Fixes (3-4 hours)

#### TASK-2.1: Fix Log File Creation
**Priority:** P0 (Critical - Blocks log viewing)
**Assigned To:** Developer
**Estimated Time:** 1.5 hours
**Dependencies:** None

**Description:**
Currently, log files are not being created when SDLC processes start. The `logs/` directory exists at the ProcessManager level, but log files are empty or the paths stored in the database point to non-existent files. Users cannot view logs at all.

**Root Cause Analysis:**
- `process_manager.py` creates a log file at line 160: `with open(log_path, 'w') as log_file:`
- The file is created, but the subprocess may not be writing to it correctly
- Need to verify the log file is being written to and is accessible

**Files to Modify:**
- `/Users/shanespeering/Dev/dev team 1a/src/web_server/process_manager.py`

**Implementation Steps:**
1. Review the `start_project()` method (lines 103-176)
2. Verify that `log_path` is correctly generated (lines 132-135)
3. Ensure the subprocess `stdout` and `stderr` are being redirected to the log file
4. Add validation to check that the log file exists and is writable before returning
5. Add error handling for file I/O operations
6. Log success/failure of log file creation

**Acceptance Criteria:**
- [ ] When a new SDLC process starts, a log file is created at `{project_root}/logs/{project_name}_{timestamp}.log`
- [ ] The log file is accessible and readable
- [ ] The `log_path` stored in the database points to an existing file
- [ ] The Log Viewer modal can successfully display log contents
- [ ] Logs are written in real-time as the process executes

**Testing Requirements:**
- Unit test: Verify log file creation in `tests/test_process_manager.py`
- Integration test: Start a project and verify log file exists and contains data
- Manual QA: Start a project, click "Logs" button, verify logs are displayed

---

#### TASK-2.2: Add `end_time` Field to Project Schema
**Priority:** P0 (Critical - Required for duration fix)
**Assigned To:** Developer
**Estimated Time:** 1 hour
**Dependencies:** None

**Description:**
Add an `end_time` timestamp field to the project data schema. This field will store the exact time a project was terminated (killed, completed, or failed), allowing accurate duration calculation even after page refresh.

**Files to Modify:**
- `/Users/shanespeering/Dev/dev team 1a/src/web_server/data_store.py`
- `/Users/shanespeering/Dev/dev team 1a/src/web_server/app.py`

**Implementation Steps:**
1. **In `data_store.py`:**
   - Update `save_project()` method to include `end_time: null` when creating new projects
   - Ensure `update_project()` method can accept `end_time` updates

2. **In `app.py`:**
   - Update `DELETE /api/projects/{id}` endpoint (lines 199-234)
   - After killing the process (line 222), add:
     ```python
     from datetime import datetime
     end_time = datetime.utcnow().isoformat() + 'Z'
     data_store.update_project(project_id, {
         'status': 'killed',
         'end_time': end_time
     })
     ```
   - Update `GET /api/projects` to include `end_time` in response

**Schema Changes:**
```json
{
  "id": "uuid",
  "name": "string",
  "path": "string",
  "pid": "int",
  "status": "string (running|killed|completed|failed)",
  "created_at": "ISO 8601 timestamp",
  "updated_at": "ISO 8601 timestamp",
  "end_time": "ISO 8601 timestamp | null",  // NEW FIELD
  "log_path": "string",
  "git_enabled": "boolean",
  "max_turns": "int"
}
```

**Acceptance Criteria:**
- [ ] New projects have `end_time: null` when created
- [ ] When a project is killed, `end_time` is set to the current server timestamp
- [ ] `GET /api/projects` returns `end_time` for all projects
- [ ] Existing projects without `end_time` are handled gracefully (backward compatibility)

**Testing Requirements:**
- Unit test: Verify `end_time` is saved correctly in `tests/test_data_store.py`
- Unit test: Verify `DELETE` endpoint sets `end_time` in `tests/test_web_server.py`
- Integration test: Kill a project, verify `end_time` is set and returned in API response

---

#### TASK-2.3: Add `status` Field Validation and Updates
**Priority:** P1 (High - Required for status-based UI logic)
**Assigned To:** Developer
**Estimated Time:** 0.5 hours
**Dependencies:** TASK-2.2

**Description:**
Ensure the `status` field is consistently updated across all project lifecycle events. Currently, status is set to 'running' when created (line 146 in app.py) and 'killed' when deleted (line 226), but we need to ensure this is comprehensive.

**Files to Modify:**
- `/Users/shanespeering/Dev/dev team 1a/src/web_server/app.py`

**Implementation Steps:**
1. Review all places where project status is set
2. Ensure status is set to 'running' on creation (already done at line 146)
3. Ensure status is set to 'killed' when DELETE is called (already done at line 226)
4. Add status validation to ensure only valid values are used
5. Consider adding 'completed' and 'failed' status handling for future use

**Status Values:**
- `running` - Process is currently executing
- `killed` - Process was manually terminated by user
- `completed` - Process finished successfully (future use)
- `failed` - Process encountered an error (future use)

**Acceptance Criteria:**
- [ ] Status is always one of the valid values
- [ ] Status is updated atomically with `end_time`
- [ ] API responses include the correct status for each project

**Testing Requirements:**
- Unit test: Verify status transitions in `tests/test_web_server.py`

---

### Phase 2: Frontend Fixes (2-3 hours)

#### TASK-2.4: Remove Dashboard Auto-Refresh
**Priority:** P1 (High - Improves UX and reduces server load)
**Assigned To:** Fiona
**Estimated Time:** 0.5 hours
**Dependencies:** None

**Description:**
Remove the 3-second auto-refresh interval from the Dashboard class. This auto-refresh causes unnecessary server load, battery drain, and UI flicker. Manual refresh via the "Refresh" button should be the only way to update the project list.

**Files to Modify:**
- `/Users/shanespeering/Dev/dev team 1a/src/web_server/static/app.js`

**Implementation Steps:**
1. **Remove auto-refresh initialization:**
   - Locate `startAutoRefresh()` call in `init()` method (line 23)
   - Comment out or delete this line: `this.startAutoRefresh();`

2. **Remove auto-refresh method:**
   - Delete or comment out the entire `startAutoRefresh()` method (lines 257-262)
   - Keep the `refresh()` method intact (lines 72-75) for manual refresh

3. **Verify manual refresh still works:**
   - Ensure the "Refresh" button click listener is attached (line 35)
   - Ensure `dashboard.refresh()` is called on button click

**Code Changes:**
```javascript
// In Dashboard.init() method (line 23):
// Remove this line:
// this.startAutoRefresh();

// Delete this method entirely (lines 257-262):
// startAutoRefresh() {
//     this.autoRefreshInterval = setInterval(() => {
//         this.refresh();
//     }, 3000);
// }
```

**Acceptance Criteria:**
- [ ] Dashboard loads once and displays projects
- [ ] No automatic API calls to `/api/projects` occur after initial load
- [ ] Waiting 60 seconds results in zero automatic API calls
- [ ] Clicking "Refresh" button successfully updates the project list
- [ ] No UI flicker or page updates without user interaction

**Testing Requirements:**
- Manual QA: Load dashboard, wait 60 seconds, verify no API calls (use browser DevTools Network tab)
- Manual QA: Click "Refresh" button, verify projects update
- Puppeteer test: Monitor network requests and verify no auto-refresh occurs (Terry to implement)

---

#### TASK-2.5: Implement Client-Side Duration Counter
**Priority:** P1 (High - Required for FR-3)
**Assigned To:** Fiona
**Estimated Time:** 1.5 hours
**Dependencies:** TASK-2.2 (requires `end_time` field)

**Description:**
Replace server-side duration calculation with client-side calculation using JavaScript. Duration should update every second for running projects and freeze for non-running projects.

**Files to Modify:**
- `/Users/shanespeering/Dev/dev team 1a/src/web_server/static/app.js`

**Implementation Steps:**
1. **Update `updateElapsedTimes()` method (lines 277-285):**
   - Add status check before calculating duration
   - Only update duration for projects with `status === 'running'`
   - Use `end_time` if available for non-running projects

2. **Update `renderProjectRow()` method (line 157):**
   - Add `data-status` attribute to `.time-display` element
   - Store both `created_at` and `end_time` as data attributes

3. **Update `calculateDuration()` method (lines 290-307):**
   - Add `status` parameter
   - If `status !== 'running'` and `end_time` exists, use `end_time` instead of current time
   - If `status !== 'running'` and `end_time` is null, use `updated_at` as fallback

**Code Changes:**
```javascript
// Update renderProjectRow() at line 157:
<td class="time-display"
    data-start="${project.created_at}"
    data-end="${project.end_time || ''}"
    data-status="${project.status}">
    ${duration}
</td>

// Update updateElapsedTimes() method:
updateElapsedTimes() {
    document.querySelectorAll('.time-display').forEach(el => {
        const startTime = el.dataset.start;
        const endTime = el.dataset.end;
        const status = el.dataset.status;

        if (startTime) {
            // Only update running projects
            if (status === 'running') {
                const duration = this.calculateDuration(startTime, null);
                el.textContent = duration;
            } else {
                // Frozen duration for non-running projects
                const duration = this.calculateDuration(startTime, endTime || null);
                el.textContent = duration;
            }
        }
    });
}

// Update calculateDuration() signature (line 290):
calculateDuration(startTime, endTime = null) {
    const start = new Date(startTime);
    const end = endTime ? new Date(endTime) : new Date();

    const diff = Math.floor((end - start) / 1000); // seconds

    if (diff < 60) {
        return `${diff}s`;
    } else if (diff < 3600) {
        const minutes = Math.floor(diff / 60);
        const seconds = diff % 60;
        return `${minutes}m ${seconds}s`;
    } else {
        const hours = Math.floor(diff / 3600);
        const minutes = Math.floor((diff % 3600) / 60);
        return `${hours}h ${minutes}m`;
    }
}
```

**Acceptance Criteria:**
- [ ] Running projects show duration incrementing every second
- [ ] Killed projects show frozen duration
- [ ] Duration format matches existing format: `{seconds}s`, `{minutes}m {seconds}s`, `{hours}h {minutes}m`
- [ ] No API calls are required for duration updates
- [ ] Duration is accurate even after page refresh (uses `end_time` from database)
- [ ] Projects without `end_time` fall back to `updated_at` gracefully

**Testing Requirements:**
- Manual QA: Start a project, verify duration increments every second
- Manual QA: Kill a project, verify duration freezes immediately
- Manual QA: Refresh page, verify killed project duration remains frozen at correct value
- Puppeteer test: Verify duration updates client-side (Terry to implement)

---

#### TASK-2.6: Implement Conditional Log Polling
**Priority:** P1 (High - Reduces server load)
**Assigned To:** Fiona
**Estimated Time:** 1 hour
**Dependencies:** None

**Description:**
Update the LogViewer class to only poll for log updates when the modal is open AND auto-scroll is enabled. Currently, polling may occur when the modal is closed, wasting server resources.

**Files to Modify:**
- `/Users/shanespeering/Dev/dev team 1a/src/web_server/static/app.js`

**Implementation Steps:**
1. **Update `startPolling()` method (lines 735-740):**
   - Add check for auto-scroll checkbox state
   - Only start interval if modal is open AND auto-scroll is enabled

2. **Update auto-scroll toggle event listener (lines 661-666):**
   - When auto-scroll is unchecked, call `stopPolling()`
   - When auto-scroll is re-checked, call `startPolling()`

3. **Ensure polling stops when modal is closed:**
   - Verify `close()` method calls `stopPolling()` (already done at line 726)

**Code Changes:**
```javascript
// Update startPolling() method:
startPolling() {
    this.stopPolling();

    // Only poll if auto-scroll is enabled
    const autoScrollToggle = document.getElementById('log-auto-scroll');
    if (autoScrollToggle && autoScrollToggle.checked) {
        this.pollInterval = setInterval(() => {
            this.loadLogs();
        }, 2000);
    }
}

// Update auto-scroll toggle event listener (line 663):
autoScrollToggle.addEventListener('change', (e) => {
    this.autoScroll = e.target.checked;

    // Start or stop polling based on auto-scroll state
    if (this.autoScroll) {
        this.startPolling();
    } else {
        this.stopPolling();
    }
});
```

**Acceptance Criteria:**
- [ ] When Log Viewer modal is closed, zero API calls to `/api/projects/{id}/logs` are made
- [ ] When Log Viewer modal is open with auto-scroll enabled, logs poll every 2 seconds
- [ ] When Log Viewer modal is open with auto-scroll disabled, no automatic polling occurs
- [ ] Manual "Refresh" button works regardless of auto-scroll state
- [ ] Toggling auto-scroll on/off starts/stops polling immediately

**Testing Requirements:**
- Manual QA: Open log viewer with auto-scroll off, wait 30 seconds, verify no API calls
- Manual QA: Enable auto-scroll, verify polling starts immediately
- Manual QA: Disable auto-scroll, verify polling stops immediately
- Puppeteer test: Verify conditional polling behavior (Terry to implement)

---

### Phase 3: Testing and Validation (2-3 hours)

#### TASK-2.7: Update Backend Unit Tests
**Priority:** P1 (High - Required for QA sign-off)
**Assigned To:** Terry
**Estimated Time:** 1.5 hours
**Dependencies:** TASK-2.1, TASK-2.2, TASK-2.3

**Description:**
Update existing backend unit tests to cover new functionality and verify bug fixes.

**Files to Modify:**
- `/Users/shanespeering/Dev/dev team 1a/tests/test_process_manager.py`
- `/Users/shanespeering/Dev/dev team 1a/tests/test_data_store.py`
- `/Users/shanespeering/Dev/dev team 1a/tests/test_web_server.py`

**Test Cases to Add:**

**In `test_process_manager.py`:**
```python
def test_log_file_creation():
    """Test that log files are created when starting a project."""
    pm = ProcessManager()
    project_path = "/Users/shanespeering/Dev/test-project"

    pid, log_path = pm.start_project(project_path)

    # Verify log file exists
    assert os.path.exists(log_path)

    # Verify log file is writable
    assert os.access(log_path, os.W_OK)

    # Clean up
    pm.kill_project(pid)

def test_log_file_naming_convention():
    """Test that log files follow the correct naming pattern."""
    pm = ProcessManager()
    project_path = "/Users/shanespeering/Dev/test-project"

    pid, log_path = pm.start_project(project_path)

    # Verify naming pattern: {project_name}_{timestamp}.log
    assert re.match(r'test-project_\d{8}_\d{6}\.log$', os.path.basename(log_path))

    # Clean up
    pm.kill_project(pid)
```

**In `test_data_store.py`:**
```python
def test_end_time_field():
    """Test that end_time field is included in project schema."""
    ds = DataStore('test_data.json')

    project_data = {
        'name': 'Test Project',
        'path': '/test/path',
        'pid': 12345,
        'status': 'running',
        'log_path': '/logs/test.log',
        'git_enabled': False,
        'max_turns': 200
    }

    project_id = ds.save_project(project_data)
    project = ds.get_project(project_id)

    # Verify end_time is null for new projects
    assert project.get('end_time') is None

    # Update with end_time
    end_time = datetime.utcnow().isoformat() + 'Z'
    ds.update_project(project_id, {'end_time': end_time, 'status': 'killed'})

    updated_project = ds.get_project(project_id)
    assert updated_project['end_time'] == end_time
    assert updated_project['status'] == 'killed'
```

**In `test_web_server.py`:**
```python
def test_delete_project_sets_end_time(client):
    """Test that deleting a project sets end_time."""
    # Create a project first
    response = client.post('/api/projects', json={
        'path': '/Users/shanespeering/Dev/test-project',
        'git_enabled': False,
        'max_turns': 200
    })
    assert response.status_code == 201
    project_id = response.json['project_id']

    # Delete the project
    response = client.delete(f'/api/projects/{project_id}')
    assert response.status_code == 200

    # Verify end_time is set
    response = client.get(f'/api/projects/{project_id}')
    project = response.json['project']

    assert project['status'] == 'killed'
    assert project['end_time'] is not None
    assert project['end_time'] != project['created_at']
```

**Acceptance Criteria:**
- [ ] All new tests pass
- [ ] Test coverage remains above 95%
- [ ] Tests validate log file creation
- [ ] Tests validate `end_time` field behavior
- [ ] Tests validate status transitions

**Testing Requirements:**
- Run: `pytest tests/test_process_manager.py -v`
- Run: `pytest tests/test_data_store.py -v`
- Run: `pytest tests/test_web_server.py -v`
- Verify all tests pass

---

#### TASK-2.8: Create Puppeteer Integration Tests
**Priority:** P1 (High - Required for QA sign-off)
**Assigned To:** Terry
**Estimated Time:** 1.5 hours
**Dependencies:** TASK-2.4, TASK-2.5, TASK-2.6

**Description:**
Create comprehensive Puppeteer tests to validate frontend behavior and verify bug fixes from a user perspective.

**Files to Create:**
- `/Users/shanespeering/Dev/dev team 1a/tests/integration/test_dashboard_behavior.js` (if using JS tests)
- OR extend existing Python-based Puppeteer tests if framework exists

**Test Cases to Implement:**

```javascript
// Test 1: Verify no auto-refresh
test('Dashboard does not auto-refresh', async () => {
    // Navigate to dashboard
    await page.goto('http://localhost:5000');

    // Track network requests
    const requests = [];
    page.on('request', req => {
        if (req.url().includes('/api/projects')) {
            requests.push(req);
        }
    });

    // Wait 30 seconds
    await page.waitForTimeout(30000);

    // Should only be 1 request (initial load)
    expect(requests.length).toBe(1);
});

// Test 2: Manual refresh works
test('Manual refresh button updates projects', async () => {
    await page.goto('http://localhost:5000');

    // Click refresh button
    await page.click('#refresh-btn');

    // Wait for response
    await page.waitForResponse(response =>
        response.url().includes('/api/projects') && response.status() === 200
    );

    // Verify projects are displayed
    const projects = await page.$$('.projects-table tbody tr');
    expect(projects.length).toBeGreaterThanOrEqual(0);
});

// Test 3: Duration counter increments for running projects
test('Duration counter increments every second', async () => {
    await page.goto('http://localhost:5000');

    // Find a running project's duration element
    const durationEl = await page.$('.time-display[data-status="running"]');
    if (durationEl) {
        const initialDuration = await durationEl.textContent();

        // Wait 2 seconds
        await page.waitForTimeout(2000);

        const updatedDuration = await durationEl.textContent();

        // Duration should have changed
        expect(updatedDuration).not.toBe(initialDuration);
    }
});

// Test 4: Duration freezes when project is killed
test('Duration freezes when project is killed', async () => {
    await page.goto('http://localhost:5000');

    // Find a running project with a Kill button
    const killButton = await page.$('.kill-btn');
    if (killButton) {
        // Get project row
        const row = await killButton.evaluateHandle(btn => btn.closest('tr'));
        const durationEl = await row.$('.time-display');

        // Click kill button
        await page.click('.kill-btn');
        await page.waitForTimeout(1000); // Wait for status update

        // Get duration
        const frozenDuration = await durationEl.textContent();

        // Wait 3 seconds
        await page.waitForTimeout(3000);

        // Duration should not have changed
        const stillFrozen = await durationEl.textContent();
        expect(stillFrozen).toBe(frozenDuration);
    }
});

// Test 5: Log viewer only polls when modal is open with auto-scroll
test('Log viewer conditional polling', async () => {
    await page.goto('http://localhost:5000');

    // Track log API requests
    const logRequests = [];
    page.on('request', req => {
        if (req.url().includes('/logs')) {
            logRequests.push(req);
        }
    });

    // Wait 10 seconds with modal closed
    await page.waitForTimeout(10000);
    expect(logRequests.length).toBe(0);

    // Open log viewer
    await page.click('.view-logs-btn');
    await page.waitForSelector('#log-viewer-modal:not(.hidden)');

    // Wait 5 seconds (should poll at least 2 times at 2-second intervals)
    await page.waitForTimeout(5000);
    expect(logRequests.length).toBeGreaterThanOrEqual(2);

    // Disable auto-scroll
    await page.uncheck('#log-auto-scroll');

    // Clear request log
    logRequests.length = 0;

    // Wait 10 seconds
    await page.waitForTimeout(10000);
    expect(logRequests.length).toBe(0); // No polling when auto-scroll disabled
});
```

**Acceptance Criteria:**
- [ ] All Puppeteer tests pass
- [ ] Tests validate no auto-refresh behavior
- [ ] Tests validate client-side duration updates
- [ ] Tests validate duration freezing on kill
- [ ] Tests validate conditional log polling
- [ ] Screenshots are captured for passing tests

**Testing Requirements:**
- Run all Puppeteer tests
- Capture screenshots of successful test runs
- Provide screenshots to Tony for QA validation

---

#### TASK-2.9: Manual QA Testing and Validation
**Priority:** P0 (Critical - Required for completion)
**Assigned To:** Tony
**Estimated Time:** 1.5 hours
**Dependencies:** All previous tasks

**Description:**
Perform comprehensive manual QA testing to validate all bug fixes work correctly in real-world usage. This is the final gate before declaring work complete.

**QA Test Plan:**

**1. Log File Creation and Viewing:**
- [ ] Start a new SDLC process via the UI
- [ ] Verify the process starts successfully
- [ ] Immediately click "Logs" button
- [ ] Verify log viewer opens and displays log contents
- [ ] Verify logs are updating in real-time
- [ ] Verify log file exists at `{project_root}/logs/{project_name}_{timestamp}.log`
- [ ] Take screenshot of working log viewer

**2. No Auto-Refresh:**
- [ ] Load the dashboard
- [ ] Open browser DevTools Network tab
- [ ] Wait 60 seconds without interaction
- [ ] Verify ZERO API calls to `/api/projects` after initial load
- [ ] Take screenshot of Network tab showing no requests

**3. Manual Refresh:**
- [ ] Click "Refresh" button
- [ ] Verify API call is made to `/api/projects`
- [ ] Verify project list updates
- [ ] Take screenshot of successful refresh

**4. Client-Side Duration Counter:**
- [ ] Start a new project
- [ ] Observe duration counter incrementing every second
- [ ] Verify format is correct (e.g., "45s", "5m 30s", "2h 15m")
- [ ] Take screenshot of duration updating

**5. Duration Freezes When Killed:**
- [ ] Start a project and let it run for 30+ seconds
- [ ] Note the current duration (e.g., "35s")
- [ ] Click "Kill" button
- [ ] Verify duration immediately freezes
- [ ] Wait 10 seconds
- [ ] Verify duration has not changed
- [ ] Refresh the page
- [ ] Verify duration is still frozen at the same value
- [ ] Take screenshot of frozen duration

**6. Conditional Log Polling:**
- [ ] Open browser DevTools Network tab
- [ ] With Log Viewer modal closed, wait 30 seconds
- [ ] Verify zero log API calls
- [ ] Open Log Viewer modal with auto-scroll enabled
- [ ] Wait 10 seconds
- [ ] Verify log API calls occur every 2 seconds
- [ ] Uncheck auto-scroll checkbox
- [ ] Wait 10 seconds
- [ ] Verify log polling stops (no new API calls)
- [ ] Take screenshot of Network tab showing conditional polling

**7. Cross-Browser Testing:**
- [ ] Test all scenarios in Chrome
- [ ] Test all scenarios in Firefox
- [ ] Test all scenarios in Safari (if on macOS)

**8. Error Handling:**
- [ ] Try to view logs for a project with missing log file
- [ ] Verify graceful error message is displayed
- [ ] Verify no console errors or UI breakage

**Acceptance Criteria:**
- [ ] All QA test scenarios pass
- [ ] Screenshots are captured for all critical features
- [ ] No console errors or warnings
- [ ] Premium user experience is maintained
- [ ] All bugs listed in PRD are fixed

**Deliverables:**
- QA test results document
- Screenshots of all passing scenarios
- Final sign-off approval

---

#### TASK-2.10: Code Review and Security Audit
**Priority:** P1 (High - Required before merge)
**Assigned To:** Colin
**Estimated Time:** 1 hour
**Dependencies:** All development tasks (TASK-2.1 through TASK-2.6)

**Description:**
Perform comprehensive code review and security audit of all changes before they are merged to main.

**Review Checklist:**

**Code Quality:**
- [ ] Code follows existing style and conventions
- [ ] No unnecessary code duplication
- [ ] Comments are clear and helpful
- [ ] Variable names are descriptive
- [ ] Error handling is comprehensive

**Security:**
- [ ] No new security vulnerabilities introduced
- [ ] Input validation is maintained
- [ ] No path traversal risks
- [ ] No XSS vulnerabilities in frontend code
- [ ] No command injection risks

**Performance:**
- [ ] No memory leaks introduced
- [ ] Interval timers are properly cleaned up
- [ ] No blocking operations on main thread
- [ ] Database queries are efficient

**Testing:**
- [ ] All tests pass
- [ ] Test coverage is adequate (>95%)
- [ ] Edge cases are covered

**Documentation:**
- [ ] Code changes are documented
- [ ] API contract changes are documented
- [ ] README is updated if needed

**Acceptance Criteria:**
- [ ] All code review items are addressed
- [ ] No security vulnerabilities found
- [ ] Code is approved for merge

**Deliverables:**
- Code review approval
- List of any issues found and resolved

---

### Phase 4: Build Verification and Deployment (1 hour)

#### TASK-2.11: Build Verification
**Priority:** P0 (Critical - MANDATORY before completion)
**Assigned To:** Cowboy
**Estimated Time:** 0.5 hours
**Dependencies:** All tasks complete, Colin's approval

**Description:**
Verify that all code compiles and builds successfully. This is MANDATORY before any QA sign-off.

**Build Steps:**
1. Run linters and code quality tools:
   ```bash
   # Python linting
   flake8 src/web_server/
   pylint src/web_server/

   # JavaScript linting
   eslint src/web_server/static/app.js
   ```

2. Run all tests:
   ```bash
   # Unit tests
   pytest tests/test_process_manager.py -v
   pytest tests/test_data_store.py -v
   pytest tests/test_web_server.py -v

   # Integration tests
   pytest tests/integration/ -v

   # All tests
   pytest tests/ -v --cov=src/web_server --cov-report=html
   ```

3. Verify test coverage:
   ```bash
   # Check coverage report
   open htmlcov/index.html
   # Verify coverage is above 95%
   ```

4. Manual smoke test:
   ```bash
   # Start the server
   python -m src.web_server.app

   # Verify server starts without errors
   # Open http://localhost:5000
   # Perform quick smoke test of core features
   ```

**Acceptance Criteria:**
- [ ] All linters pass with zero errors
- [ ] All tests pass (unit, integration, e2e)
- [ ] Test coverage is above 95%
- [ ] Server starts without errors
- [ ] Basic smoke test passes

**Deliverables:**
- Build success confirmation
- Test coverage report
- Screenshot of all tests passing

---

#### TASK-2.12: Documentation and Deployment
**Priority:** P1 (High - Required for completion)
**Assigned To:** Cowboy
**Estimated Time:** 0.5 hours
**Dependencies:** TASK-2.11, Tony's QA approval

**Description:**
Update documentation and prepare for deployment.

**Files to Update:**
- `/Users/shanespeering/Dev/dev team 1a/README.md` - Update changelog
- `/Users/shanespeering/Dev/dev team 1a/issues/issue-2-web-server-bug-fixes/COMPLETION_REPORT.md` - Create completion report

**Completion Report Contents:**
```markdown
# Issue #2 Completion Report

## Summary
All four critical bugs in the Web Server Interface have been fixed:
1. ✅ Log files are now created and viewable
2. ✅ Dashboard auto-refresh removed (90% reduction in API calls)
3. ✅ Duration counter now client-side and freezes on termination
4. ✅ Log polling is conditional (only when viewing logs)

## Changes Made
- Backend: Added end_time field, improved log file handling
- Frontend: Removed auto-refresh, client-side duration, conditional polling
- Tests: 95%+ coverage, all tests passing

## QA Sign-Off
- Tony approved: [DATE]
- Screenshots: [LINK TO SCREENSHOTS]

## Metrics
- API calls reduced by 90% during idle periods
- Log viewing success rate: 100% (previously 0%)
- Duration accuracy: 100% (previously incorrect after kill)
```

**Acceptance Criteria:**
- [ ] Documentation is updated
- [ ] Completion report is created
- [ ] All screenshots are organized and linked
- [ ] Changes are committed to git

**Deliverables:**
- Updated README
- Completion report
- Git commits with proper messages

---

## Task Dependencies Graph

```
TASK-2.1 (Log Files) ─────┐
                          │
TASK-2.2 (end_time) ──────┼─────► TASK-2.7 (Backend Tests) ──┐
                          │                                    │
TASK-2.3 (status) ────────┘                                    │
                                                               │
TASK-2.4 (No Auto-Refresh) ──┐                                │
                              │                                │
TASK-2.5 (Client Duration) ──┼────► TASK-2.8 (Puppeteer) ────┤
                              │                                │
TASK-2.6 (Conditional Poll) ──┘                                │
                                                               │
                                                               ▼
                                                        TASK-2.10 (Code Review)
                                                               │
                                                               ▼
                                                        TASK-2.11 (Build)
                                                               │
                                                               ▼
                                                        TASK-2.9 (QA)
                                                               │
                                                               ▼
                                                        TASK-2.12 (Docs)
```

---

## Implementation Sequence

### Week 1, Day 1 (4 hours):
1. TASK-2.1: Fix log file creation (Developer)
2. TASK-2.2: Add end_time field (Developer)
3. TASK-2.3: Status validation (Developer)
4. TASK-2.4: Remove auto-refresh (Fiona)

### Week 1, Day 2 (4 hours):
5. TASK-2.5: Client-side duration (Fiona)
6. TASK-2.6: Conditional polling (Fiona)
7. TASK-2.7: Backend tests (Terry)

### Week 1, Day 3 (3 hours):
8. TASK-2.8: Puppeteer tests (Terry)
9. TASK-2.10: Code review (Colin)
10. TASK-2.11: Build verification (Cowboy)

### Week 1, Day 4 (2 hours):
11. TASK-2.9: QA testing (Tony)
12. TASK-2.12: Documentation (Cowboy)

**Total:** 13 hours (conservative estimate with buffer)

---

## Success Metrics

**Before Bug Fixes:**
- Log viewing success rate: 0%
- API calls per hour (idle): ~1,200
- Duration accuracy after kill: 0%
- Battery impact: High

**After Bug Fixes:**
- Log viewing success rate: 100%
- API calls per hour (idle): ~0
- Duration accuracy after kill: 100%
- Battery impact: Minimal

---

## Risk Assessment

**Low Risk:**
- TASK-2.1, TASK-2.2, TASK-2.3 (Backend changes are well-contained)
- TASK-2.4 (Simple removal of auto-refresh)

**Medium Risk:**
- TASK-2.5 (Client-side duration requires careful timing logic)
- TASK-2.6 (Conditional polling requires proper state management)

**Mitigation:**
- Comprehensive testing at each phase
- Code review before merge
- Manual QA verification
- Rollback plan if issues arise

---

## Rollback Plan

If critical issues are discovered after deployment:

1. **Immediate Rollback:**
   ```bash
   git revert <commit-hash>
   git push origin main
   ```

2. **Identify Issue:**
   - Review error logs
   - Check browser console for frontend errors
   - Review server logs for backend errors

3. **Fix Forward:**
   - Create hotfix branch
   - Implement fix
   - Run full test suite
   - Deploy hotfix

---

## Notes

- All time estimates are in **Claude real time**, not human time
- Test coverage must remain above **95%**
- No breaking changes allowed
- Maintain backward compatibility with existing projects in database
- All changes must pass Colin's security review
- Tony's QA sign-off is MANDATORY before completion
- Cowboy must verify build succeeds BEFORE QA sign-off

---

**Created by:** Cowboy (Lead Engineer)
**Date:** 2025-10-09
**Status:** Ready for Implementation
