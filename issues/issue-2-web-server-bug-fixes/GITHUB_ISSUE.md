# Issue #2: Web Server Interface - Critical Bug Fixes

## Summary

The Web Server Interface (deployed in Issue #1) has four critical bugs that prevent core functionality and degrade user experience. This issue tracks the fixes required to restore proper operation.

## Bugs Identified

### 1. Log Files Not Being Created (P0 - Critical)
**Problem:** No logs directory exists, and no log files are being created when SDLC processes run.

**Impact:** Users cannot view logs in the UI. Log Viewer modal is completely non-functional.

**Expected:** `logs/` directory with log files for each process execution.

**Current:** No `logs/` directory, no log files written, `log_path` points to non-existent files.

---

### 2. Incorrect Auto-Refresh Behavior (P1 - High)
**Problem:** Main dashboard auto-refreshes every 3 seconds constantly.

**Impact:** Poor UX (UI flicker), unnecessary server load, battery drain, wasteful API calls.

**Expected:** Dashboard should NOT auto-refresh. Only refresh on manual button click.

**Current:** Dashboard polls `/api/projects` every 3 seconds indefinitely.

---

### 3. Duration Counter Bug After Job Kill (P0 - Critical)
**Problem:** Duration counter continues counting even after job is killed.

**Impact:** Displays incorrect runtime metrics, undermines user trust, confusing UX.

**Expected:** Duration should freeze when job status changes to terminated/killed.

**Current:** Duration continues incrementing indefinitely after kill.

---

### 4. Duration Counter Should Be Client-Side (P1 - High)
**Problem:** Duration is calculated server-side, requiring constant polling.

**Impact:** Inefficient architecture, forces unnecessary API calls.

**Expected:** Duration calculated client-side from `created_at` timestamp.

**Current:** Duration recalculated on every server poll.

---

## Requirements Overview

### Backend Changes Required
- Ensure `process_manager.py` creates `logs/` directory
- Verify `log_path` is correctly stored in database
- Add `end_time` field to projects when they complete/terminate
- Set `end_time` in `DELETE /api/projects/{id}` endpoint

### Frontend Changes Required
- Remove dashboard auto-refresh polling interval
- Implement client-side duration counter (updates every 1 second)
- Add status-based logic to stop/start duration counter
- Ensure log viewer only polls when modal is open AND auto-scroll is enabled

## Acceptance Criteria

### AC-1: Log Files Created
- Given a new SDLC process is started
- When the process begins execution
- Then a log file is created in `logs/` directory
- And the log file path is stored in the database
- And logs are viewable in the Log Viewer modal

### AC-2: No Dashboard Auto-Refresh
- Given I am viewing the main dashboard
- When I wait for 60 seconds
- Then no API calls should be made automatically
- And duration counters should update every second client-side
- And I can manually click Refresh to update project list

### AC-3: Duration Stops When Job Ends
- Given a job is running with duration counting up
- When I kill the job
- Then the duration counter freezes immediately
- And shows the final runtime duration
- And does not continue incrementing

### AC-4: Log Viewer Auto-Refresh Only
- Given the Log Viewer modal is closed
- When I wait for 30 seconds
- Then no log API calls should be made
- Given the Log Viewer modal is open with auto-scroll enabled
- When I wait for 5 seconds
- Then logs should be fetched every 2 seconds and auto-scrolled

## Testing Requirements
- Unit tests for log file creation
- Unit tests for client-side duration calculation
- Integration tests for conditional polling
- Manual QA for UX validation
- Verify no API calls during idle periods

## Success Metrics
- Zero unnecessary API calls on dashboard (90% reduction)
- 100% of processes have accessible log files
- Duration accuracy: 100% match between actual and displayed runtime
- User satisfaction: No auto-refresh complaints

## Priority
- **P0 (Critical):** Log file creation, duration counter freeze bug
- **P1 (High):** Remove dashboard auto-refresh, client-side duration

## Estimated Effort
- **Total:** 8-10 hours (Claude real time)
- **Backend Fixes:** 3-4 hours
- **Frontend Fixes:** 3-4 hours
- **Testing & QA:** 2-3 hours

## Related Documents
- **PRD:** `/issues/issue-2-web-server-bug-fixes/PRD.md`
- **Original Implementation:** Issue #1

## Labels
`bug`, `p0-critical`, `p1-high`, `web-interface`, `logging`, `performance`