# Product Requirements Document: Web Server Interface Bug Fixes

**Document Version:** 1.0
**Last Updated:** 2025-10-09
**Status:** Draft
**Primary Issue:** #2

## Product overview

This document outlines critical bug fixes and improvements required for the Web Server Interface (Issue #1) of the SDLC Framework Manager. The interface has been successfully deployed but exhibits several critical bugs that prevent proper functionality, degrade user experience, and create unnecessary resource consumption. This PRD addresses four primary issues: missing log file creation, excessive auto-refresh polling, duration counter bugs, and inefficient client-server architecture.

### Product summary

The Web Server Interface provides a dashboard for managing SDLC processes, viewing logs, and monitoring project status. The current implementation has functional deficiencies that prevent users from viewing logs, cause battery drain from unnecessary polling, and display incorrect runtime metrics. These fixes will restore the intended functionality and create a performant, efficient user experience.

## Goals

### Business goals

- **Restore Log Viewing Functionality** - Enable users to view process logs through the UI, which is currently completely broken
- **Reduce Server Load** - Eliminate unnecessary API calls by 90% to improve scalability and reduce infrastructure costs
- **Improve User Experience** - Provide accurate real-time feedback without UI flickering or battery drain
- **Build User Trust** - Display accurate runtime metrics to maintain credibility and usability

### User goals

- **View Process Logs** - Users need to view logs to debug issues and monitor SDLC process execution
- **Monitor Projects Efficiently** - Users want to see project status without constant page refreshes or battery drain
- **Accurate Metrics** - Users need reliable duration counters that freeze when jobs terminate
- **Responsive Interface** - Users expect immediate visual updates without waiting for server polling

### Non-goals

- **New Features** - This PRD focuses exclusively on bug fixes, not new functionality
- **UI Redesign** - Visual design remains unchanged; only behavior is fixed
- **Performance Optimization Beyond Polling** - Other performance improvements are out of scope
- **Mobile Responsiveness** - Mobile optimization is not addressed in this iteration

## User personas

### Key user types

1. **Developer** - Uses the interface daily to manage SDLC processes for their projects
2. **DevOps Engineer** - Monitors multiple projects, views logs for troubleshooting
3. **Engineering Manager** - Checks project status and reviews logs for team oversight

### Basic persona details

**Persona: Sarah - Senior Developer**
- **Role:** Full-stack developer managing 3-5 active projects
- **Goals:** Quickly start SDLC processes, monitor execution, view logs when issues arise
- **Pain Points:** Cannot view logs (critical blocker), battery drains from constant polling, confused by duration counter continuing after job termination
- **Technical Level:** High - understands SDLC processes and expects professional tooling

**Persona: Mike - DevOps Engineer**
- **Role:** Manages infrastructure and monitors automated processes
- **Goals:** Monitor all running processes, troubleshoot failures via logs, ensure system health
- **Pain Points:** Log viewer completely non-functional, excessive API calls cause server load alerts, inaccurate metrics reduce trust in the tool
- **Technical Level:** Expert - expects production-grade reliability

### Role-based access

All users have equivalent access to the dashboard and log viewing functionality. No role-based access control is required for this bug fix iteration.

## Functional requirements

### FR-1: Log file creation and storage (P0 - Critical)

**Description:** The system must create and store log files for every SDLC process that is started.

**Requirements:**
- When a new SDLC process starts via `process_manager.py`, the system must create a `logs/` directory in the project root if it does not exist
- Each process must generate a unique log file with the naming pattern: `{project_name}_{timestamp}.log`
- Log files must be written in real-time as the process executes
- The log file path must be stored in the `log_path` field in the data store for each project
- The `log_path` must be validated to ensure it points to an existing, accessible file
- Log files must be readable by the Log Viewer API endpoint

**Acceptance Criteria:**
- Given a user starts a new SDLC process
- When the process begins execution
- Then a log file is created at `{project_root}/logs/{project_name}_{timestamp}.log`
- And the `log_path` is stored in the database
- And the Log Viewer modal can successfully display the log contents

**Current State:** Log files are not being created. The `logs/` directory does not exist. Log paths may be stored but point to non-existent files.

**Priority:** P0 - Blocks primary functionality (log viewing)

### FR-2: Remove auto-refresh from main dashboard (P1 - High)

**Description:** The main dashboard must not automatically poll the server for project updates.

**Requirements:**
- Remove the 3-second auto-refresh interval from the Dashboard class (`app.js` lines 257-262)
- Implement manual refresh via the "Refresh" button only
- The "Refresh" button must trigger `dashboard.refresh()` and update the projects list
- No automatic API calls to `/api/projects` should occur after initial page load

**Acceptance Criteria:**
- Given the dashboard is loaded with projects displayed
- When 30 seconds elapse with no user interaction
- Then zero API calls to `/api/projects` should be made
- And the project list remains static until manual refresh
- And the Refresh button successfully updates the project list when clicked

**Current State:** Dashboard auto-refreshes every 3 seconds (`startAutoRefresh()` method), causing unnecessary server load and battery drain.

**Priority:** P1 - High impact on UX and resource consumption

### FR-3: Implement client-side duration counter (P1 - High)

**Description:** Project duration must be calculated on the client-side using the `created_at` timestamp, not server-side polling.

**Requirements:**
- Duration calculation must occur in JavaScript using `created_at` (or `start_time` if available) from the project data
- Duration counter must update every 1 second using a client-side interval
- Duration format must remain consistent: `{seconds}s`, `{minutes}m {seconds}s`, or `{hours}h {minutes}m`
- Duration counter must only update for projects with `status === 'running'`
- Duration counter must freeze when `status !== 'running'` (e.g., 'completed', 'killed', 'failed')

**Acceptance Criteria:**
- Given a project is running with `created_at = "2025-10-09T10:00:00Z"` and current time is `10:05:30`
- When the dashboard renders the project row
- Then the duration displays as "5m 30s"
- And the duration increments by 1 second every second
- And no API calls are required for duration updates

**Current State:** Duration is recalculated on every server poll (every 3 seconds), requiring constant API requests.

**Priority:** P1 - Supports FR-2 and improves efficiency

### FR-4: Fix duration counter after job termination (P0 - Critical)

**Description:** Duration counter must freeze when a job is killed, completed, or terminated.

**Requirements:**
- When a project's status changes to 'killed', 'completed', 'failed', or any non-running state, the duration counter must stop incrementing
- The system must store an `end_time` timestamp when a project is terminated
- Final duration must be calculated from `created_at` to `end_time`
- If `end_time` is not available, duration must be calculated from `created_at` to `updated_at`
- Client-side duration update interval must skip projects where `status !== 'running'`

**Acceptance Criteria:**
- Given a project is running with duration counting up
- When the user clicks "Kill" and the project status changes to "killed"
- Then the duration counter immediately stops incrementing
- And the final duration is displayed (e.g., "3m 45s")
- And the duration remains frozen even after manual refresh

**Current State:** Duration counter continues counting indefinitely after a job is killed, showing incorrect runtime.

**Priority:** P0 - Displays incorrect data, undermines user trust

### FR-5: Conditional auto-refresh for log viewer (P1 - High)

**Description:** Log auto-refresh must only occur when the Log Viewer modal is open AND auto-scroll is enabled.

**Requirements:**
- Log polling must only start when `logViewer.open()` is called
- Log polling must only occur when the `#log-auto-scroll` checkbox is checked
- If auto-scroll is disabled, polling must stop
- Polling interval must remain at 2 seconds when active
- When the Log Viewer modal is closed, polling must immediately stop
- Manual refresh via the "Refresh" button in the Log Viewer must always work regardless of auto-scroll state

**Acceptance Criteria:**
- Given the Log Viewer modal is closed
- When 30 seconds elapse
- Then zero API calls to `/api/projects/{id}/logs` should be made
- Given the Log Viewer modal is open with auto-scroll enabled
- When 5 seconds elapse
- Then at least 2 log API calls should be made (at 2s and 4s intervals)
- Given the Log Viewer modal is open with auto-scroll disabled
- When 30 seconds elapse
- Then zero automatic log API calls should be made (manual refresh still works)

**Current State:** Log polling works correctly but needs to be confirmed it only occurs when modal is open.

**Priority:** P1 - Prevents unnecessary API calls when logs are not being viewed

## User experience

### Entry points

1. **Dashboard Load** - User navigates to `http://localhost:5000/` and sees project list
2. **Start Project** - User clicks "Start New Project" button to launch SDLC process
3. **View Logs** - User clicks "Logs" button on any project row
4. **Kill Process** - User clicks "Kill" button on running project
5. **Refresh Dashboard** - User clicks "Refresh" button to update project list

### Core experience

**Dashboard View (Post-Fix):**
- User loads dashboard and sees all projects
- Duration counters increment every second for running projects
- Duration counters are frozen for completed/killed projects
- No background polling occurs
- User can click "Refresh" to manually update project list

**Log Viewing (Post-Fix):**
- User clicks "Logs" button on any project
- Log Viewer modal opens and displays log contents immediately
- If auto-scroll is enabled, logs auto-refresh every 2 seconds
- If auto-scroll is disabled, logs remain static until manual refresh
- User can toggle auto-scroll on/off to control polling

**Project Termination (Post-Fix):**
- User clicks "Kill" on running project
- Project status immediately changes to "killed"
- Duration counter freezes at final runtime
- User sees accurate final duration (e.g., "2m 15s")

### Advanced features

Not applicable - this PRD focuses on core functionality fixes only.

### UI/UX highlights

- **No Flickering** - Removal of auto-refresh eliminates UI flicker every 3 seconds
- **Battery Efficiency** - Client-side duration calculation reduces CPU/battery usage
- **Accurate Metrics** - Frozen duration counters on terminated jobs provide trustworthy data
- **Conditional Polling** - Log auto-refresh only when actively viewing logs reduces server load
- **Immediate Feedback** - Client-side duration updates provide instant visual response

## Narrative

Sarah, a senior developer, opens the SDLC Framework Manager dashboard to check on her running projects. She sees three projects listed with durations incrementing smoothly every second. One project finished an hour ago and shows a frozen duration of "45m 30s" - she knows exactly how long it ran. She notices her laptop battery isn't draining like before because the page isn't constantly refreshing. When she clicks the "Logs" button on a failed project, the Log Viewer opens instantly and shows the full execution log. She enables auto-scroll to watch the logs update in real-time as her running process continues. After finding the error, she closes the log viewer and returns to the dashboard. Everything feels fast, accurate, and professional - exactly what she expects from a production tool.

## Success metrics

### User-centric metrics

- **Log Access Rate:** 100% of users can successfully view logs (currently 0%)
- **Duration Accuracy:** 100% of terminated projects show correct final duration (currently incorrect)
- **User Satisfaction:** Zero complaints about auto-refresh behavior (currently high complaint rate)

### Business metrics

- **API Call Reduction:** 90% reduction in `/api/projects` endpoint calls
- **Server Load:** 90% reduction in unnecessary GET requests during idle periods
- **Battery Impact:** Measurable reduction in client-side CPU usage

### Technical metrics

- **Log File Creation Rate:** 100% of started processes have accessible log files
- **Polling Efficiency:** Log polling only occurs when Log Viewer is open with auto-scroll enabled
- **Duration Update Latency:** Duration counters update within 100ms (client-side calculation)

## Technical considerations

### Integration points

- **Frontend (app.js):**
  - Modify `Dashboard.startAutoRefresh()` to remove auto-refresh
  - Modify `Dashboard.startTimeUpdates()` to implement client-side duration with status checks
  - Modify `LogViewer.startPolling()` to check auto-scroll state before polling

- **Backend (process_manager.py):**
  - Ensure `logs/` directory creation in `start_project()` method
  - Validate `log_path` exists before returning from `start_project()`

- **Backend (app.py):**
  - Add `end_time` field to project metadata when status changes to non-running
  - Ensure `DELETE /api/projects/{id}` endpoint sets `end_time` when killing project

- **Backend (data_store.py):**
  - Add `end_time` field to project schema
  - Ensure `updated_at` is set when project status changes

### Data storage and privacy

- **Log Files:** Stored in `{project_root}/logs/` directory with filenames `{project_name}_{timestamp}.log`
- **Project Metadata:** JSON file at `{project_root}/data/projects.json` contains:
  - `id` (UUID)
  - `name` (string)
  - `path` (string)
  - `pid` (int)
  - `status` (string: 'running', 'killed', 'completed', 'failed')
  - `created_at` (ISO 8601 timestamp)
  - `updated_at` (ISO 8601 timestamp)
  - `end_time` (ISO 8601 timestamp, nullable)
  - `log_path` (string, absolute path)
  - `git_enabled` (boolean)
  - `max_turns` (int)

**No PII is stored.** All data is local to the user's machine.

### Scalability and performance

- **Reduced API Load:** Elimination of auto-refresh reduces API calls from ~1200/hour to ~0/hour during idle periods
- **Client-Side Efficiency:** Duration calculations in JavaScript are near-zero overhead (simple date math)
- **Log Polling Control:** Conditional polling prevents wasteful API calls when logs aren't being actively viewed
- **File I/O:** Log file creation uses buffered writes; no performance impact expected

### Potential challenges

1. **Timestamp Synchronization**
   - **Challenge:** Client and server clocks may be out of sync, causing duration calculation discrepancies
   - **Mitigation:** Use server-provided timestamps (`created_at`, `end_time`) for all calculations, not client-side `new Date()`

2. **Status Update Latency**
   - **Challenge:** When a job is killed, there may be a delay before status updates in the UI
   - **Mitigation:** Force a refresh after DELETE operation completes; ensure status change is immediate

3. **Existing Log Files**
   - **Challenge:** Existing projects may not have log files if they were created before this fix
   - **Mitigation:** Add validation in Log Viewer to display "Log file not found" message gracefully

4. **Browser Tab Inactive**
   - **Challenge:** Browsers throttle JavaScript intervals when tab is inactive, causing duration counters to lag
   - **Mitigation:** Accept this behavior; duration will update when tab becomes active again (better than constant polling)

## Milestones and sequencing

### Project estimate

- **Total Effort:** 8-10 hours (Claude real time)
- **Team Size:** 1 developer (Cowboy), 1 code reviewer (Colin), 1 tester (Terry), 1 QA (Tony)

### Suggested phases

**Phase 1: Backend Fixes (3-4 hours)**
- Implement log file creation in `process_manager.py`
- Add `end_time` field to project schema in `data_store.py`
- Update `DELETE /api/projects/{id}` to set `end_time` in `app.py`
- Verify log files are created and stored correctly
- **Deliverable:** All projects have accessible log files

**Phase 2: Frontend Duration Fix (2-3 hours)**
- Remove auto-refresh from `Dashboard.startAutoRefresh()`
- Implement client-side duration calculation in `Dashboard.updateElapsedTimes()`
- Add status check to freeze duration counters for non-running projects
- **Deliverable:** Duration counters update client-side and freeze when jobs terminate

**Phase 3: Log Viewer Conditional Polling (1-2 hours)**
- Modify `LogViewer.startPolling()` to check auto-scroll state
- Stop polling when auto-scroll is disabled or modal is closed
- Verify no log API calls occur when modal is closed
- **Deliverable:** Log polling only occurs when actively viewing logs

**Phase 4: Testing and QA (2-3 hours)**
- Unit tests for log file creation
- Unit tests for client-side duration calculation
- Integration tests for conditional log polling
- Manual QA validation
- **Deliverable:** All tests pass, QA sign-off complete

## User stories

### US-001: Log file creation on process start
**Description:** As a developer, I want log files to be created when I start an SDLC process so that I can view process execution details later.

**Acceptance Criteria:**
- Given I start a new SDLC process for project "/Users/dev/myproject"
- When the process begins execution
- Then a log file is created at "{project_root}/logs/myproject_{timestamp}.log"
- And the `log_path` field in the database points to this file
- And the log file is writable and contains process output

---

### US-002: View logs in Log Viewer modal
**Description:** As a developer, I want to click the "Logs" button and see my process logs so that I can debug issues.

**Acceptance Criteria:**
- Given a project exists with a valid `log_path`
- When I click the "Logs" button on the project row
- Then the Log Viewer modal opens
- And the log contents are displayed in the modal
- And I can read the full log output

---

### US-003: Handle missing log files gracefully
**Description:** As a user, I want to see a clear error message if a log file is missing so that I understand why logs aren't displayed.

**Acceptance Criteria:**
- Given a project exists but the log file is missing or deleted
- When I click the "Logs" button
- Then the Log Viewer modal opens
- And displays a message: "Log file not found or inaccessible"
- And I am not shown a generic error or broken UI

---

### US-004: Manual dashboard refresh only
**Description:** As a user, I want the dashboard to remain static unless I manually refresh so that I avoid unnecessary battery drain and UI flicker.

**Acceptance Criteria:**
- Given the dashboard is loaded with 5 projects displayed
- When I wait for 60 seconds without interaction
- Then the project list remains unchanged
- And no API calls to `/api/projects` are made automatically
- And my laptop battery is not drained by constant polling

---

### US-005: Refresh dashboard on button click
**Description:** As a user, I want to click the "Refresh" button to manually update the project list so that I can see the latest status.

**Acceptance Criteria:**
- Given the dashboard is displaying stale project data
- When I click the "Refresh" button
- Then an API call to `/api/projects` is made
- And the project list updates with the latest data
- And duration counters reflect current values

---

### US-006: Client-side duration counter for running projects
**Description:** As a user, I want to see project duration increment every second for running projects so that I can monitor execution time in real-time.

**Acceptance Criteria:**
- Given a project is running with `created_at = "2025-10-09T10:00:00Z"` and current time is `10:05:00`
- When the dashboard renders the project row
- Then the duration displays as "5m 0s"
- And after 1 second, the duration updates to "5m 1s"
- And duration continues incrementing every second
- And no server polling is required for duration updates

---

### US-007: Frozen duration counter for terminated projects
**Description:** As a user, I want the duration counter to freeze when a project is killed or completes so that I see the accurate final runtime.

**Acceptance Criteria:**
- Given a project is running with duration "3m 45s"
- When I click "Kill" and the status changes to "killed"
- Then the duration immediately freezes at "3m 45s"
- And the duration no longer increments
- And after refreshing the page, the duration still shows "3m 45s"

---

### US-008: Duration calculation from end_time when available
**Description:** As a system, I want to calculate final duration using `end_time` when available so that duration is accurate even if the page is refreshed later.

**Acceptance Criteria:**
- Given a project was killed with `created_at = "2025-10-09T10:00:00Z"` and `end_time = "2025-10-09T10:03:45Z"`
- When I load the dashboard 2 hours later
- Then the duration displays as "3m 45s"
- And the duration does not show "2h 3m 45s"
- And the duration is calculated from `created_at` to `end_time`, not current time

---

### US-009: Set end_time when project is killed
**Description:** As a system, I want to store `end_time` when a project is killed so that final duration can be calculated accurately.

**Acceptance Criteria:**
- Given a project is running with PID 12345
- When I call `DELETE /api/projects/{id}`
- Then the project status is set to "killed"
- And the `end_time` field is set to the current server timestamp
- And the `updated_at` field is updated
- And subsequent API calls return the `end_time` value

---

### US-010: Log auto-refresh only when modal is open
**Description:** As a user, I want logs to auto-refresh only when I'm viewing the Log Viewer modal so that server resources aren't wasted when I'm not viewing logs.

**Acceptance Criteria:**
- Given the Log Viewer modal is closed
- When 30 seconds elapse
- Then zero API calls to `/api/projects/{id}/logs` are made
- And no log polling occurs in the background

---

### US-011: Log auto-refresh only when auto-scroll is enabled
**Description:** As a user, I want logs to stop auto-refreshing when I disable auto-scroll so that I can read logs without them constantly updating.

**Acceptance Criteria:**
- Given the Log Viewer modal is open with auto-scroll enabled
- When I uncheck the "Auto-scroll" checkbox
- Then log polling stops immediately
- And no further API calls to `/api/projects/{id}/logs` are made automatically
- And I can still click "Refresh" to manually update logs

---

### US-012: Log auto-refresh when auto-scroll is re-enabled
**Description:** As a user, I want logs to resume auto-refreshing when I re-enable auto-scroll so that I can see real-time updates again.

**Acceptance Criteria:**
- Given the Log Viewer modal is open with auto-scroll disabled
- When I check the "Auto-scroll" checkbox
- Then log polling resumes immediately
- And API calls to `/api/projects/{id}/logs` are made every 2 seconds
- And logs auto-scroll to the bottom on each update

---

### US-013: Stop log polling when modal is closed
**Description:** As a user, I want log polling to stop immediately when I close the Log Viewer modal so that server resources are not wasted.

**Acceptance Criteria:**
- Given the Log Viewer modal is open with auto-scroll enabled and logs are polling
- When I click the "X" button to close the modal
- Then the modal closes
- And log polling stops immediately
- And no further API calls to `/api/projects/{id}/logs` are made

---

### US-014: Duration format consistency
**Description:** As a user, I want duration to display in a consistent, readable format so that I can quickly understand how long processes have been running.

**Acceptance Criteria:**
- Given a project has been running for 45 seconds
- Then duration displays as "45s"
- Given a project has been running for 5 minutes and 30 seconds
- Then duration displays as "5m 30s"
- Given a project has been running for 2 hours and 15 minutes
- Then duration displays as "2h 15m"

---

### US-015: Duration counter only updates for running projects
**Description:** As a system, I want to skip duration updates for non-running projects so that client-side resources are not wasted.

**Acceptance Criteria:**
- Given 10 projects are displayed: 2 running, 8 completed/killed
- When the client-side duration update interval fires
- Then only the 2 running projects have their duration recalculated
- And the 8 non-running projects are skipped
- And duration calculation completes in under 10ms

---

### US-016: Logs directory created automatically
**Description:** As a system, I want to create the `logs/` directory if it doesn't exist so that log files can be written successfully.

**Acceptance Criteria:**
- Given the project root is "/Users/dev/sdlc-framework"
- And the `logs/` directory does not exist
- When the first SDLC process is started
- Then the directory "/Users/dev/sdlc-framework/logs/" is created
- And has write permissions for the application
- And subsequent log files are written to this directory

---

### US-017: Log file naming convention
**Description:** As a developer, I want log files to have unique, descriptive names so that I can identify which logs belong to which project execution.

**Acceptance Criteria:**
- Given I start a project named "myproject" at timestamp "20251009_103045"
- Then the log file is named "myproject_20251009_103045.log"
- And the file is located at "{project_root}/logs/myproject_20251009_103045.log"
- And the filename does not conflict with existing log files

---

### US-018: Real-time log writing
**Description:** As a developer, I want logs to be written in real-time as the process executes so that I can view progress immediately.

**Acceptance Criteria:**
- Given an SDLC process is running and writing output
- When I open the Log Viewer modal after 5 seconds
- Then the log file contains at least the first 5 seconds of output
- And I don't have to wait for the process to complete to see logs

---

### US-019: Status-based UI rendering
**Description:** As a user, I want to see different actions available based on project status so that I only see relevant options.

**Acceptance Criteria:**
- Given a project has status "running"
- Then the "Kill" button is displayed in the Actions column
- Given a project has status "killed" or "completed"
- Then the "Kill" button is not displayed
- And only the "Logs" button is shown

---

### US-020: Dashboard loads without auto-refresh
**Description:** As a user, I want the dashboard to load once and remain static so that I can review project status without constant UI updates.

**Acceptance Criteria:**
- Given I navigate to the dashboard URL
- When the page loads
- Then one API call to `/api/projects` is made
- And the project list is rendered
- And no further API calls occur automatically
- And I can review the project list without it changing unexpectedly