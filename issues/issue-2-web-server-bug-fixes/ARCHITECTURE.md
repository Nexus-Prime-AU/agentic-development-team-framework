# Architecture Overview: Web Server Bug Fixes

**Issue:** #2
**Created:** 2025-10-09
**Lead Engineer:** Cowboy

---

## System Architecture

### Current Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Browser (Client)                      │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                 app.js (Frontend)                     │  │
│  │                                                        │  │
│  │  ├─ Dashboard Class                                   │  │
│  │  │  ├─ Project List Rendering                        │  │
│  │  │  ├─ Auto-Refresh (REMOVE - TASK-2.4) ⚠️          │  │
│  │  │  ├─ Duration Counter (FIX - TASK-2.5) ⚠️         │  │
│  │  │  └─ Manual Refresh                                │  │
│  │  │                                                    │  │
│  │  ├─ LogViewer Class                                  │  │
│  │  │  ├─ Log Display                                   │  │
│  │  │  └─ Polling (FIX - TASK-2.6) ⚠️                  │  │
│  │  │                                                    │  │
│  │  └─ ProjectStartDialog Class                         │  │
│  │     └─ Project Creation Form                         │  │
│  └────────────────────────────────────────────────────────┘
│                           │                                  │
│                           │ HTTP/JSON                        │
└───────────────────────────┼──────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Flask Server (Backend)                    │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                   app.py (API)                        │  │
│  │                                                        │  │
│  │  GET  /api/projects          → List all projects     │  │
│  │  POST /api/projects          → Start new project     │  │
│  │  GET  /api/projects/{id}     → Get project details   │  │
│  │  DELETE /api/projects/{id}   → Kill project (FIX) ⚠️ │  │
│  │  GET  /api/projects/{id}/logs → Get logs             │  │
│  └────────────────────┬─────────────────────────────────┘  │
│                       │                                     │
│  ┌────────────────────┴─────────────┬───────────────────┐  │
│  │                                  │                   │  │
│  ▼                                  ▼                   ▼  │
│  ┌──────────────────┐  ┌──────────────────┐  ┌─────────┐ │
│  │ ProcessManager   │  │   DataStore      │  │Security │ │
│  │                  │  │                  │  │         │ │
│  │ ├─ start_project │  │ ├─ save_project │  │Validator│ │
│  │ │  (FIX) ⚠️     │  │ │  (FIX) ⚠️     │  │         │ │
│  │ ├─ kill_project  │  │ ├─ update_proj  │  │         │ │
│  │ │  (FIX) ⚠️     │  │ │  (FIX) ⚠️     │  │         │ │
│  │ └─ get_status    │  │ └─ get_project  │  │         │ │
│  └──────────────────┘  └──────────────────┘  └─────────┘ │
│           │                      │                         │
└───────────┼──────────────────────┼─────────────────────────┘
            │                      │
            ▼                      ▼
┌─────────────────────┐  ┌──────────────────────┐
│  logs/              │  │  data/               │
│  ├─ project1_*.log  │  │  └─ projects.json    │
│  └─ project2_*.log  │  │     (ADD end_time) ⚠️│
│  (FIX CREATION) ⚠️ │  └──────────────────────┘
└─────────────────────┘
```

**Legend:** ⚠️ = Requires changes in this issue

---

## Component Responsibilities

### Frontend (app.js)

#### Dashboard Class
**Current Issues:**
- Auto-refreshes every 3 seconds (unnecessary server load)
- Duration is recalculated on server every poll (inefficient)

**Fixes:**
- Remove `startAutoRefresh()` method
- Implement client-side duration calculation
- Only refresh on manual button click

**Methods:**
```javascript
init()                  // Initialize dashboard
loadProjects()          // Fetch projects from API (manual only)
refresh()               // Manual refresh trigger
render()                // Render project table
updateElapsedTimes()    // Update durations CLIENT-SIDE (FIX)
calculateDuration()     // Calculate duration from timestamps (FIX)
```

#### LogViewer Class
**Current Issues:**
- May poll when modal is closed (needs verification)
- Polling should be conditional on auto-scroll state

**Fixes:**
- Only poll when modal is open AND auto-scroll enabled
- Stop polling when auto-scroll is disabled

**Methods:**
```javascript
open()              // Open modal, load logs, start polling
close()             // Close modal, stop polling
startPolling()      // Start 2-second polling (FIX - conditional)
stopPolling()       // Stop polling
loadLogs()          // Fetch logs from API
```

---

### Backend (Python/Flask)

#### app.py (Flask API)
**Endpoints:**

```python
GET /api/projects
├─ Returns: { projects: [...] }
└─ Changes: Include end_time in response

POST /api/projects
├─ Body: { path, git_enabled, max_turns }
├─ Returns: { project_id, pid, log_path }
└─ Changes: Verify log file creation

DELETE /api/projects/{id}
├─ Returns: { message }
└─ Changes: Set end_time and status='killed' ⚠️

GET /api/projects/{id}/logs
├─ Returns: { logs }
└─ Changes: None (already works if logs exist)
```

**TASK-2.2 Changes:**
```python
@app.route('/api/projects/<project_id>', methods=['DELETE'])
def delete_project(project_id: str):
    # Kill process
    killed = process_manager.kill_project(pid)

    if killed:
        # NEW: Set end_time and status
        from datetime import datetime
        end_time = datetime.utcnow().isoformat() + 'Z'
        data_store.update_project(project_id, {
            'status': 'killed',
            'end_time': end_time  # NEW FIELD
        })
```

---

#### process_manager.py
**Current Issues:**
- Log files may not be created correctly
- No validation that log file is writable

**Fixes:**
- Verify log file exists and is writable before returning
- Add error handling for file I/O

**TASK-2.1 Changes:**
```python
def start_project(self, project_path, max_turns=200, git_enabled=False):
    # ... existing code ...

    # Generate log path
    log_path = os.path.join(self.logs_dir, log_filename)

    # Launch process
    with open(log_path, 'w') as log_file:
        process = subprocess.Popen(...)

    # NEW: Validate log file creation
    if not os.path.exists(log_path):
        raise RuntimeError(f"Log file not created: {log_path}")

    if not os.access(log_path, os.W_OK):
        raise RuntimeError(f"Log file not writable: {log_path}")

    logger.info(f"Log file created successfully: {log_path}")

    return pid, log_path
```

---

#### data_store.py
**Current Issues:**
- No `end_time` field in project schema

**Fixes:**
- Add `end_time` field (nullable)
- Ensure backward compatibility

**TASK-2.2 Schema Changes:**
```python
# OLD SCHEMA
{
    "id": "uuid",
    "name": "string",
    "path": "string",
    "pid": "int",
    "status": "string",
    "created_at": "ISO 8601",
    "updated_at": "ISO 8601",
    "log_path": "string",
    "git_enabled": "boolean",
    "max_turns": "int"
}

# NEW SCHEMA
{
    "id": "uuid",
    "name": "string",
    "path": "string",
    "pid": "int",
    "status": "string",
    "created_at": "ISO 8601",
    "updated_at": "ISO 8601",
    "end_time": "ISO 8601 | null",  # NEW
    "log_path": "string",
    "git_enabled": "boolean",
    "max_turns": "int"
}
```

---

## Data Flow Diagrams

### Before Bug Fixes (Current - Inefficient)

#### Dashboard Auto-Refresh Loop
```
Browser                    Flask Server              Data Store
   │                            │                         │
   │──── GET /api/projects ────→│                         │
   │                            │──── list_projects() ───→│
   │                            │←─── projects[] ─────────│
   │←─── { projects } ──────────│                         │
   │                            │                         │
   │ (wait 3 seconds)           │                         │
   │                            │                         │
   │──── GET /api/projects ────→│  (UNNECESSARY) ⚠️       │
   │                            │──── list_projects() ───→│
   │                            │←─── projects[] ─────────│
   │←─── { projects } ──────────│                         │
   │                            │                         │
   │ (wait 3 seconds)           │                         │
   │                            │                         │
   │──── GET /api/projects ────→│  (UNNECESSARY) ⚠️       │
   │     [repeats forever]      │                         │
```

**Problems:**
- 1,200 API calls per hour during idle
- Battery drain from constant network activity
- Server load from unnecessary requests
- Duration recalculated on server every time

---

### After Bug Fixes (Efficient)

#### Dashboard Manual Refresh Only
```
Browser                    Flask Server              Data Store
   │                            │                         │
   │──── GET /api/projects ────→│                         │
   │                            │──── list_projects() ───→│
   │                            │←─── projects[] ─────────│
   │←─── { projects } ──────────│                         │
   │                            │                         │
   │ (NO AUTO-REFRESH) ✅       │                         │
   │ (Duration updates          │                         │
   │  client-side every 1s) ✅  │                         │
   │                            │                         │
   │ [User clicks Refresh]      │                         │
   │                            │                         │
   │──── GET /api/projects ────→│                         │
   │                            │──── list_projects() ───→│
   │                            │←─── projects[] ─────────│
   │←─── { projects } ──────────│                         │
```

**Benefits:**
- ~0 API calls per hour during idle (90% reduction)
- No battery drain
- Minimal server load
- Duration updates instantly in browser

---

### Kill Project Flow (With end_time)

#### Before Fix
```
Browser                    Flask Server              Data Store
   │                            │                         │
   │─── DELETE /api/projects/1 ─→│                         │
   │                            │── kill_project(pid) ───→│
   │                            │                         │
   │                            │── update_project() ────→│
   │                            │   { status: 'killed' }  │
   │                            │   (NO end_time) ⚠️     │
   │                            │                         │
   │←─── { message: 'killed' } ─│                         │
   │                            │                         │
   │ Duration continues         │                         │
   │ counting up ⚠️            │                         │
```

#### After Fix
```
Browser                    Flask Server              Data Store
   │                            │                         │
   │─── DELETE /api/projects/1 ─→│                         │
   │                            │── kill_project(pid) ───→│
   │                            │                         │
   │                            │── update_project() ────→│
   │                            │   {                     │
   │                            │     status: 'killed',   │
   │                            │     end_time: '2025...' │ ✅
   │                            │   }                     │
   │                            │                         │
   │←─── { message: 'killed' } ─│                         │
   │                            │                         │
   │ Duration freezes at        │                         │
   │ correct value ✅          │                         │
```

---

## Performance Impact Analysis

### API Call Reduction

**Before Fix:**
```
Dashboard Auto-Refresh: Every 3 seconds
├─ API calls per minute: 20
├─ API calls per hour: 1,200
├─ API calls per day: 28,800
└─ Server CPU: ~5% constant baseline
```

**After Fix:**
```
Dashboard Manual Refresh: On user click only
├─ API calls per minute: ~0 (idle)
├─ API calls per hour: ~0-5 (average 1-2 manual refreshes)
├─ API calls per day: ~50-100
└─ Server CPU: <0.1% baseline

Reduction: 90%+ ✅
```

---

### Duration Calculation Performance

**Before Fix:**
```javascript
// Server-side calculation on every poll
GET /api/projects
└─ For each project:
    └─ Calculate: current_time - created_at
    └─ Format: "{hours}h {minutes}m"
    └─ Return in JSON

Performance:
├─ Server CPU per request: ~2-5ms per project
├─ Network latency: ~50-200ms
├─ Total latency: ~100-300ms per refresh
└─ Executed every 3 seconds
```

**After Fix:**
```javascript
// Client-side calculation every 1 second
setInterval(() => {
    projects.forEach(project => {
        if (project.status === 'running') {
            duration = now - project.created_at;
        } else {
            duration = project.end_time - project.created_at;
        }
    });
}, 1000);

Performance:
├─ Browser CPU per update: <1ms total
├─ Network latency: 0ms (no network call)
├─ Total latency: <1ms
└─ More accurate (updates every 1s vs 3s)
```

---

## Security Considerations

### Log File Path Validation

**Already Implemented:**
```python
# In app.py, get_project_logs() endpoint
validated_path = path_validator.validate_log_path(log_path)
```

**No Changes Needed:** Path validation is already robust and prevents path traversal attacks.

---

### Input Validation

**Already Implemented:**
```python
# In app.py, create_project() endpoint
max_turns = InputValidator.validate_max_turns(max_turns)
validated_path = process_manager._validate_project_path(project_path)
```

**No Changes Needed:** Input validation remains strong.

---

### API Authentication

**Already Implemented:**
```python
@app.route('/api/projects', methods=['GET'])
@require_auth  # Decorator ensures authentication
def list_projects():
    ...
```

**No Changes Needed:** All API endpoints are protected.

---

## Testing Strategy

### Unit Tests

**Backend:**
```python
# test_process_manager.py
- test_log_file_creation()
- test_log_file_naming_convention()
- test_log_file_writable()

# test_data_store.py
- test_end_time_field()
- test_end_time_null_on_creation()
- test_end_time_set_on_update()

# test_web_server.py
- test_delete_project_sets_end_time()
- test_delete_project_sets_status_killed()
```

**Frontend:**
```javascript
// Manual testing required (no Jest framework currently)
// - Verify duration updates client-side
// - Verify no auto-refresh occurs
// - Verify conditional polling
```

---

### Integration Tests

**Puppeteer:**
```javascript
// test_dashboard_behavior.js
- test_no_auto_refresh()
- test_manual_refresh_works()
- test_duration_increments_running()
- test_duration_freezes_when_killed()
- test_log_viewer_conditional_polling()
```

---

### Manual QA Tests

**Critical Paths:**
1. Start project → Verify logs created → View logs
2. Start project → Let run 30s → Kill → Verify duration freezes
3. Load dashboard → Wait 60s → Verify no API calls
4. Open log viewer → Disable auto-scroll → Verify no polling

---

## Backward Compatibility

### Handling Missing end_time

**Scenario:** Existing projects in database don't have `end_time` field.

**Solution:**
```javascript
// In calculateDuration():
calculateDuration(startTime, endTime = null) {
    const start = new Date(startTime);

    // Use end_time if available, otherwise use current time
    const end = endTime ? new Date(endTime) : new Date();

    const diff = Math.floor((end - start) / 1000);
    // ... format duration
}
```

**Result:** Old projects without `end_time` will show continuously incrementing duration (existing behavior maintained).

---

### Database Migration

**Not Required:** Adding nullable `end_time` field doesn't require migration.

**Strategy:**
1. New projects get `end_time: null` on creation
2. Old projects missing `end_time` are treated as `null`
3. Frontend handles `null` gracefully by using current time

---

## Rollback Strategy

If critical issues arise:

### Quick Rollback
```bash
git revert <commit-hash>
git push origin main
```

### Rollback Impact
- Backend changes are isolated (no schema migration)
- Frontend changes can be reverted independently
- No data corruption risk (end_time is nullable)

---

## Future Enhancements

**Out of Scope for This Issue:**

1. **Real-time Updates via WebSockets**
   - Replace polling with WebSocket push notifications
   - More efficient than even manual refresh

2. **Project Status Auto-Detection**
   - Automatically set status to 'completed' or 'failed'
   - Currently only 'running' and 'killed' are implemented

3. **Log Streaming**
   - Stream logs in real-time without polling
   - Use Server-Sent Events (SSE) or WebSockets

4. **Duration Persistence**
   - Store calculated duration in database
   - Avoid recalculation on every page load

---

## Key Architectural Decisions

### Why Client-Side Duration?
- **Performance:** No server load for simple time calculation
- **Accuracy:** Updates every 1 second vs 3 seconds
- **Responsiveness:** Instant updates without network latency
- **Efficiency:** No API calls required for time display

### Why Remove Auto-Refresh?
- **User Control:** Users decide when to refresh
- **Resource Efficiency:** Reduces battery drain and server load
- **UI Stability:** No flickering or unexpected updates
- **Scalability:** Server can handle more concurrent users

### Why Conditional Polling for Logs?
- **Efficiency:** Only poll when user is actively viewing logs
- **Flexibility:** Manual refresh always available
- **UX:** Auto-scroll toggle gives user control

---

**Created by:** Cowboy (Lead Engineer)
**Date:** 2025-10-09
**Status:** Reference Document
