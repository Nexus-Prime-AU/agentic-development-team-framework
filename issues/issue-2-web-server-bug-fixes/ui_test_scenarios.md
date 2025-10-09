# UI Test Scenarios: Issue #2 - Web Server Bug Fixes

**QA Engineer:** Tony - Senior QA Engineer
**Date:** 2025-10-09
**Test Framework:** Puppeteer + Manual Testing
**Issue:** #2 - Web Server Interface Bug Fixes

---

## Overview

This document defines comprehensive UI test scenarios for validating all bug fixes and security patches. Each scenario includes:
- Test objective
- Preconditions
- Test steps
- Expected results
- Actual results
- Pass/fail criteria

---

## Test Scenario 1: Dashboard No Auto-Refresh

### Test Information
- **ID:** UI-001
- **Priority:** P0 (Critical)
- **Bug Fix:** #2 - Remove auto-refresh
- **Type:** Functional, Performance

### Test Objective
Verify the dashboard does NOT automatically refresh every 3 seconds, reducing unnecessary API calls and battery drain.

### Preconditions
- Server is running on http://localhost:8000
- At least one project exists in the system
- Browser DevTools is open with Network tab visible

### Test Steps
1. Navigate to http://localhost:8000
2. Wait for initial page load to complete
3. Clear Network tab
4. Start a timer for 30 seconds
5. Do NOT interact with the page
6. After 30 seconds, count API calls to `/api/projects`

### Expected Results
- Initial page load makes ONE call to `/api/projects`
- After clearing network tab, ZERO additional calls are made in 30 seconds
- No UI flickering or updates occur
- Duration counters update smoothly every second

### Actual Results
```
[TO BE FILLED DURING TESTING]
```

### Pass/Fail Criteria
- **PASS:** 0 API calls in 30 seconds
- **FAIL:** Any API calls to `/api/projects` after initial load

### Automation Strategy
```javascript
test('Dashboard does not auto-refresh', async () => {
  await page.goto('http://localhost:8000');

  const requests = [];
  page.on('request', req => {
    if (req.url().includes('/api/projects')) {
      requests.push({ time: Date.now(), url: req.url() });
    }
  });

  await page.waitForTimeout(30000); // 30 seconds

  // Should only be 1 request (initial load)
  expect(requests.length).toBe(1);
});
```

### Status
⬜ NOT EXECUTED

---

## Test Scenario 2: Manual Refresh Button

### Test Information
- **ID:** UI-002
- **Priority:** P0 (Critical)
- **Bug Fix:** #2 - Manual refresh functionality
- **Type:** Functional

### Test Objective
Verify the "Refresh" button successfully updates the project list on demand.

### Preconditions
- Server is running on http://localhost:8000
- At least one project exists
- Browser DevTools Network tab is open

### Test Steps
1. Navigate to http://localhost:8000
2. Wait for initial page load
3. Note the current project list
4. Clear Network tab
5. Click the "Refresh" button
6. Observe Network tab
7. Verify project list updates

### Expected Results
- "Refresh" button is visible and clickable
- Clicking button triggers ONE API call to `/api/projects`
- Project list updates with latest data
- Duration counters reflect current values
- No console errors

### Actual Results
```
[TO BE FILLED DURING TESTING]
```

### Pass/Fail Criteria
- **PASS:** 1 API call made, project list updates successfully
- **FAIL:** No API call, or project list doesn't update

### Automation Strategy
```javascript
test('Manual refresh button updates projects', async () => {
  await page.goto('http://localhost:8000');

  let apiCallCount = 0;
  page.on('request', req => {
    if (req.url().includes('/api/projects')) {
      apiCallCount++;
    }
  });

  await page.click('#refresh-btn');
  await page.waitForResponse(response =>
    response.url().includes('/api/projects') && response.status() === 200
  );

  expect(apiCallCount).toBeGreaterThanOrEqual(1);
});
```

### Status
⬜ NOT EXECUTED

---

## Test Scenario 3: Client-Side Duration Counter

### Test Information
- **ID:** UI-003
- **Priority:** P0 (Critical)
- **Bug Fix:** #3 - Client-side duration calculation
- **Type:** Functional, Performance

### Test Objective
Verify duration counters update every second on the client-side WITHOUT server polling.

### Preconditions
- Server is running
- At least one project with status "running" exists
- Browser DevTools Network tab is open

### Test Steps
1. Navigate to http://localhost:8000
2. Identify a running project in the list
3. Note the current duration value (e.g., "1m 23s")
4. Clear Network tab
5. Wait 3 seconds
6. Note the new duration value (should be "1m 26s")
7. Verify Network tab shows NO API calls during this time

### Expected Results
- Duration increments every 1 second
- After 3 seconds, duration has increased by 3 seconds
- NO API calls to `/api/projects` during duration updates
- Duration format is correct: "Xs", "Xm Ys", "Xh Ym"

### Actual Results
```
[TO BE FILLED DURING TESTING]
```

### Pass/Fail Criteria
- **PASS:** Duration updates every second, no API calls
- **FAIL:** Duration doesn't update, or API calls are made

### Automation Strategy
```javascript
test('Duration counter increments every second', async () => {
  await page.goto('http://localhost:8000');

  const durationEl = await page.$('.time-display[data-status="running"]');
  if (!durationEl) {
    console.log('No running projects found');
    return;
  }

  const initialDuration = await page.evaluate(el => el.textContent, durationEl);

  await page.waitForTimeout(2000); // Wait 2 seconds

  const updatedDuration = await page.evaluate(el => el.textContent, durationEl);

  expect(updatedDuration).not.toBe(initialDuration);
});
```

### Status
⬜ NOT EXECUTED

---

## Test Scenario 4: Duration Freeze on Kill

### Test Information
- **ID:** UI-004
- **Priority:** P0 (Critical)
- **Bug Fix:** #3 - Duration freeze after job kill
- **Type:** Functional, Data Integrity

### Test Objective
Verify duration counter freezes at the exact moment a project is killed.

### Preconditions
- Server is running
- A test project is running with active process

### Test Steps
1. Navigate to http://localhost:8000
2. Start a new project or identify a running project
3. Wait for duration to reach at least "30s"
4. Note the EXACT duration (e.g., "35s")
5. Click the "Kill" button immediately
6. Observe duration for 10 seconds
7. Verify duration has not changed
8. Refresh the browser page (F5 or Cmd+R)
9. Verify duration is still frozen at the same value

### Expected Results
- Duration stops incrementing immediately after kill
- Final duration is frozen (e.g., "35s")
- Duration does NOT change after 10 seconds
- Status changes to "killed"
- Status badge turns red
- "Kill" button disappears
- After page refresh, duration is still "35s" (not current time)

### Actual Results
```
[TO BE FILLED DURING TESTING]
```

### Pass/Fail Criteria
- **PASS:** Duration freezes immediately, persists after refresh
- **FAIL:** Duration continues incrementing, or changes after refresh

### Automation Strategy
```javascript
test('Duration freezes when project is killed', async () => {
  await page.goto('http://localhost:8000');

  const killButton = await page.$('.kill-btn');
  if (!killButton) {
    console.log('No killable projects found');
    return;
  }

  const row = await page.evaluateHandle(btn => btn.closest('tr'), killButton);
  const durationEl = await row.$('.time-display');

  await page.click('.kill-btn');
  await page.waitForTimeout(1000); // Wait for kill to complete

  const frozenDuration = await page.evaluate(el => el.textContent, durationEl);

  await page.waitForTimeout(3000); // Wait 3 more seconds

  const stillFrozen = await page.evaluate(el => el.textContent, durationEl);

  expect(stillFrozen).toBe(frozenDuration);
});
```

### Status
⬜ NOT EXECUTED

---

## Test Scenario 5: Log Viewer - No Polling When Closed

### Test Information
- **ID:** UI-005
- **Priority:** P1 (High)
- **Bug Fix:** #4 - Conditional log polling
- **Type:** Functional, Performance

### Test Objective
Verify log viewer does NOT poll for log updates when modal is closed.

### Preconditions
- Server is running
- At least one project exists
- Browser DevTools Network tab is open

### Test Steps
1. Navigate to http://localhost:8000
2. Clear Network tab
3. Filter Network tab by "logs"
4. Wait 30 seconds WITHOUT opening Log Viewer modal
5. Count API calls to `/api/projects/{id}/logs`

### Expected Results
- With modal CLOSED, zero API calls to `/logs` endpoint
- No background polling occurs
- No performance impact

### Actual Results
```
[TO BE FILLED DURING TESTING]
```

### Pass/Fail Criteria
- **PASS:** 0 log API calls in 30 seconds
- **FAIL:** Any log API calls when modal is closed

### Automation Strategy
```javascript
test('Log viewer does not poll when modal is closed', async () => {
  await page.goto('http://localhost:8000');

  const logRequests = [];
  page.on('request', req => {
    if (req.url().includes('/logs')) {
      logRequests.push(req);
    }
  });

  await page.waitForTimeout(30000); // 30 seconds

  expect(logRequests.length).toBe(0);
});
```

### Status
⬜ NOT EXECUTED

---

## Test Scenario 6: Log Viewer - Polling When Open with Auto-Scroll

### Test Information
- **ID:** UI-006
- **Priority:** P1 (High)
- **Bug Fix:** #4 - Conditional log polling
- **Type:** Functional

### Test Objective
Verify log viewer polls for updates when modal is open AND auto-scroll is enabled.

### Preconditions
- Server is running
- At least one project with log file exists

### Test Steps
1. Navigate to http://localhost:8000
2. Click "Logs" button on any project
3. Verify Log Viewer modal opens
4. Ensure "Auto-scroll" checkbox is CHECKED
5. Open Network tab and filter by "logs"
6. Wait 10 seconds
7. Count API calls to `/logs` endpoint

### Expected Results
- Log Viewer modal opens successfully
- Logs are displayed
- Auto-scroll checkbox is checked by default
- Polling occurs approximately every 2 seconds
- In 10 seconds, approximately 5 log API calls are made
- Logs auto-scroll to bottom on each update

### Actual Results
```
[TO BE FILLED DURING TESTING]
```

### Pass/Fail Criteria
- **PASS:** 4-6 log API calls in 10 seconds (2-second interval)
- **FAIL:** No polling, or incorrect interval

### Automation Strategy
```javascript
test('Log viewer polls when modal is open with auto-scroll', async () => {
  await page.goto('http://localhost:8000');

  const logRequests = [];
  page.on('request', req => {
    if (req.url().includes('/logs')) {
      logRequests.push({ time: Date.now() });
    }
  });

  await page.click('.view-logs-btn');
  await page.waitForSelector('#log-viewer-modal:not(.hidden)');

  await page.waitForTimeout(10000); // 10 seconds

  expect(logRequests.length).toBeGreaterThanOrEqual(4);
  expect(logRequests.length).toBeLessThanOrEqual(6);
});
```

### Status
⬜ NOT EXECUTED

---

## Test Scenario 7: Log Viewer - Stop Polling When Auto-Scroll Disabled

### Test Information
- **ID:** UI-007
- **Priority:** P1 (High)
- **Bug Fix:** #4 - Conditional log polling
- **Type:** Functional

### Test Objective
Verify log polling stops when auto-scroll is disabled.

### Preconditions
- Server is running
- Log Viewer modal is open with auto-scroll enabled

### Test Steps
1. Navigate to http://localhost:8000
2. Open Log Viewer modal
3. Verify auto-scroll is enabled and polling is active
4. Clear Network tab
5. Uncheck the "Auto-scroll" checkbox
6. Wait 10 seconds
7. Count API calls to `/logs` endpoint
8. Re-check the "Auto-scroll" checkbox
9. Verify polling resumes

### Expected Results
- When auto-scroll is disabled:
  - Polling stops immediately
  - Zero log API calls in 10 seconds
  - Manual "Refresh" button still works
- When auto-scroll is re-enabled:
  - Polling resumes immediately
  - Log API calls restart

### Actual Results
```
[TO BE FILLED DURING TESTING]
```

### Pass/Fail Criteria
- **PASS:** 0 log API calls when auto-scroll off, polling resumes when re-enabled
- **FAIL:** Polling continues when auto-scroll off, or doesn't resume

### Automation Strategy
```javascript
test('Log polling stops when auto-scroll is disabled', async () => {
  await page.goto('http://localhost:8000');

  await page.click('.view-logs-btn');
  await page.waitForSelector('#log-viewer-modal:not(.hidden)');

  let logRequests = [];
  page.on('request', req => {
    if (req.url().includes('/logs')) {
      logRequests.push(req);
    }
  });

  // Disable auto-scroll
  await page.uncheck('#log-auto-scroll');

  // Clear request log
  logRequests = [];

  await page.waitForTimeout(10000); // 10 seconds

  expect(logRequests.length).toBe(0);
});
```

### Status
⬜ NOT EXECUTED

---

## Test Scenario 8: Log File Creation

### Test Information
- **ID:** UI-008
- **Priority:** P0 (Critical)
- **Bug Fix:** #1 - Log file creation
- **Type:** Functional, Integration

### Test Objective
Verify log files are created in the filesystem when projects start.

### Preconditions
- Server is running
- Access to filesystem at `/Users/shanespeering/Dev/dev team 1a/logs/`

### Test Steps
1. Check current contents of `logs/` directory
2. Navigate to http://localhost:8000
3. Start a new project via UI
4. Wait for project to start (status: "running")
5. Open Finder/terminal and navigate to `logs/` directory
6. Verify new log file exists
7. Verify filename matches pattern: `{project_name}_{timestamp}.log`
8. Open log file and verify it contains process output
9. Click "Logs" button in UI
10. Verify Log Viewer displays the same log contents

### Expected Results
- Log file is created immediately when project starts
- File exists in `logs/` directory
- Filename follows naming convention
- File is writable and contains data
- Log Viewer displays the log contents
- Real-time log writing occurs

### Actual Results
```
[TO BE FILLED DURING TESTING]
```

### Pass/Fail Criteria
- **PASS:** Log file exists, contains data, viewable in UI
- **FAIL:** Log file missing, empty, or not viewable

### Automation Strategy
```javascript
test('Log files are created when project starts', async () => {
  const fs = require('fs');
  const path = require('path');

  const logsDir = '/Users/shanespeering/Dev/dev team 1a/logs';
  const existingLogs = fs.readdirSync(logsDir).length;

  await page.goto('http://localhost:8000');

  // Start new project (UI automation)
  await page.click('#start-project-btn');
  await page.fill('#project-path', '/tmp/test-project');
  await page.click('#start-btn');

  await page.waitForTimeout(2000); // Wait for project to start

  const newLogs = fs.readdirSync(logsDir);
  expect(newLogs.length).toBe(existingLogs + 1);

  const latestLog = newLogs[newLogs.length - 1];
  expect(latestLog).toMatch(/test-project_\d{8}_\d{6}\.log/);
});
```

### Status
⬜ NOT EXECUTED

---

## Test Scenario 9: XSS Prevention in Status Field

### Test Information
- **ID:** UI-SEC-001
- **Priority:** P0 (Critical - Security)
- **Bug Fix:** CRITICAL-001 - XSS vulnerability
- **Type:** Security

### Test Objective
Verify malicious JavaScript in status field is properly escaped and not executed.

### Preconditions
- Server is running
- Browser console is open

### Test Steps
1. Navigate to http://localhost:8000
2. Open browser console (F12 -> Console tab)
3. Inject malicious status via console:
   ```javascript
   dashboard.projects = [{
       id: 'test-xss',
       name: 'Test Project',
       status: '<img src=x onerror=alert("XSS")>',
       created_at: new Date().toISOString()
   }];
   dashboard.render();
   ```
4. Observe the result
5. Inspect the DOM to see how status is rendered

### Expected Results
- NO alert popup appears
- Status is rendered as plain text: `&lt;img src=x onerror=alert("XSS")&gt;`
- `escapeHtml()` function properly escapes HTML entities
- No JavaScript execution occurs

### Actual Results
```
[TO BE FILLED DURING TESTING]
```

### Pass/Fail Criteria
- **PASS:** No XSS execution, status is properly escaped
- **FAIL:** Alert popup appears, or script executes

### Automation Strategy
```javascript
test('XSS in status field is prevented', async () => {
  await page.goto('http://localhost:8000');

  await page.evaluate(() => {
    window.dashboard.projects = [{
      id: 'test-xss',
      name: 'Test',
      status: '<script>window.xssExecuted = true;</script>',
      created_at: new Date().toISOString()
    }];
    window.dashboard.render();
  });

  const xssExecuted = await page.evaluate(() => window.xssExecuted);
  expect(xssExecuted).toBeUndefined();

  const statusBadge = await page.$('.status-badge');
  const innerHTML = await page.evaluate(el => el.innerHTML, statusBadge);

  expect(innerHTML).not.toContain('<script>');
  expect(innerHTML).toContain('&lt;script&gt;');
});
```

### Status
⬜ NOT EXECUTED

---

## Test Scenario 10: Status Badge Visual Consistency

### Test Information
- **ID:** UI-VIS-001
- **Priority:** P2 (Medium)
- **Type:** Visual, UX

### Test Objective
Verify status badges display correctly with appropriate color coding.

### Preconditions
- Server is running
- Projects with different statuses exist (running, killed, completed, failed)

### Test Steps
1. Navigate to http://localhost:8000
2. Identify projects with different statuses
3. Verify each status badge displays with correct:
   - Text ("Running", "Killed", "Completed", "Failed")
   - Color (running=blue, killed=red, completed=green, failed=red)
   - Format (badge style, padding, border-radius)
4. Take screenshot for visual regression baseline

### Expected Results
- All status badges are visible
- Color coding is consistent and intuitive
- Text is readable with sufficient contrast
- Badge styling is professional

### Actual Results
```
[TO BE FILLED DURING TESTING]
```

### Pass/Fail Criteria
- **PASS:** All badges display correctly with proper colors
- **FAIL:** Missing badges, wrong colors, or poor visibility

### Automation Strategy
```javascript
test('Status badges display with correct colors', async () => {
  await page.goto('http://localhost:8000');

  const badges = await page.$$('.status-badge');

  for (const badge of badges) {
    const classList = await page.evaluate(el => el.className, badge);
    const text = await page.evaluate(el => el.textContent, badge);

    // Verify badge has correct class
    expect(classList).toMatch(/status-(running|killed|completed|failed)/);

    // Verify text is capitalized
    expect(text).toMatch(/^[A-Z]/);
  }
});
```

### Status
⬜ NOT EXECUTED

---

## Test Scenario Summary

| ID | Scenario | Priority | Type | Status |
|----|----------|----------|------|--------|
| UI-001 | Dashboard No Auto-Refresh | P0 | Functional | ⬜ Pending |
| UI-002 | Manual Refresh Button | P0 | Functional | ⬜ Pending |
| UI-003 | Client-Side Duration Counter | P0 | Functional | ⬜ Pending |
| UI-004 | Duration Freeze on Kill | P0 | Functional | ⬜ Pending |
| UI-005 | Log Viewer - No Polling Closed | P1 | Functional | ⬜ Pending |
| UI-006 | Log Viewer - Polling Active | P1 | Functional | ⬜ Pending |
| UI-007 | Log Viewer - Auto-Scroll Toggle | P1 | Functional | ⬜ Pending |
| UI-008 | Log File Creation | P0 | Integration | ⬜ Pending |
| UI-SEC-001 | XSS Prevention | P0 | Security | ⬜ Pending |
| UI-VIS-001 | Status Badge Visual | P2 | Visual | ⬜ Pending |

**Total Scenarios:** 10
**Critical (P0):** 6
**High (P1):** 3
**Medium (P2):** 1

---

## Test Execution Plan

### Phase 1: Critical Functional Tests (45 minutes)
1. UI-001: No Auto-Refresh (5 min)
2. UI-002: Manual Refresh (5 min)
3. UI-003: Duration Counter (10 min)
4. UI-004: Duration Freeze (10 min)
5. UI-008: Log File Creation (15 min)

### Phase 2: Log Viewer Tests (30 minutes)
6. UI-005: No Polling Closed (10 min)
7. UI-006: Polling Active (10 min)
8. UI-007: Auto-Scroll Toggle (10 min)

### Phase 3: Security Tests (15 minutes)
9. UI-SEC-001: XSS Prevention (15 min)

### Phase 4: Visual Tests (10 minutes)
10. UI-VIS-001: Status Badges (10 min)

**Total Estimated Time:** 100 minutes (1 hour 40 minutes)

---

## Automation Coverage

### Automated Tests (Puppeteer)
- ✅ UI-001: No Auto-Refresh
- ✅ UI-002: Manual Refresh
- ✅ UI-003: Duration Counter
- ✅ UI-004: Duration Freeze
- ✅ UI-005: No Polling Closed
- ✅ UI-006: Polling Active
- ✅ UI-007: Auto-Scroll Toggle
- ✅ UI-SEC-001: XSS Prevention
- ✅ UI-VIS-001: Status Badges

### Manual Tests Required
- UI-008: Log File Creation (filesystem verification)

**Automation Coverage:** 90% (9/10 scenarios)

---

## Screenshot Requirements

### Required Screenshots for Documentation

1. **dashboard-initial-load.png** - Dashboard after initial load
2. **no-auto-refresh-network.png** - Network tab showing 0 calls in 30 seconds
3. **manual-refresh-network.png** - Network tab after refresh button click
4. **duration-counter-running.png** - Duration incrementing for running project
5. **duration-frozen-killed.png** - Duration frozen after kill
6. **log-viewer-modal-open.png** - Log Viewer modal with logs displayed
7. **log-viewer-no-polling.png** - Network tab with modal closed, no log calls
8. **log-viewer-polling-active.png** - Network tab with polling every 2 seconds
9. **log-viewer-auto-scroll-off.png** - Auto-scroll disabled, no polling
10. **logs-directory-filesystem.png** - Finder showing log files
11. **xss-prevention-console.png** - Console showing XSS attempt blocked
12. **status-badges-all.png** - All status badge colors

---

## Pass Criteria

### Overall Test Suite Pass Criteria

**Critical (P0) Tests:**
- ALL critical tests must PASS (6/6)
- Zero critical issues found

**High (P1) Tests:**
- At least 90% must PASS (3/3 preferred, 2/3 minimum)
- No blocking high-priority issues

**Security Tests:**
- ALL security tests must PASS (1/1)
- Zero security vulnerabilities

**Overall:**
- Minimum 95% pass rate (9.5/10 scenarios)
- No critical bugs
- No security vulnerabilities
- Premium UX standards met

---

**Created By:** Tony - Senior QA Engineer
**Date:** 2025-10-09
**Status:** 📋 **TEST SCENARIOS DEFINED**

---

*End of UI Test Scenarios*
