# Issue #3: SDLC Process Logging Broken - Logs Not Visible in UI

## Priority: P0 (Critical)

## Status: Open

## Description

The web server UI shows SDLC processes as "Running" but the log viewer displays no logs. The process completes successfully, but users cannot see any output or progress.

## Root Cause

The web server's `process_manager.py` creates a subprocess and redirects stdout/stderr to a log file. However, `run_sdlc.py` uses Python's logging module which creates its own log files instead of writing to stdout. This causes:

1. **Empty subprocess log file** - The file the UI reads from is 0 bytes
2. **Actual logs go elsewhere** - Python logging creates separate files (e.g., `SDLCManager.log`, `Agent.*.log`)
3. **UI cannot display logs** - Looking at wrong file path

## Evidence

```bash
# Log file created by web server (EMPTY)
-rw-r--r--  0 bytes  test_sdlc_team_20251009_105139.log

# Actual logs from Python logging module (HAS CONTENT)
-rw-r--r--  145KB  SDLCManager.log
-rw-r--r--  165KB  Agent.cowboy.log
```

## User Impact

- ❌ Users cannot see SDLC progress in real-time
- ❌ No visibility into what the agents are doing
- ❌ Cannot debug issues or errors
- ❌ Appears broken even though processes complete successfully

## Expected Behavior

1. User starts SDLC process via UI
2. Log viewer shows real-time output from all agents
3. User can see progress: PRD creation → Task breakdown → Implementation → Testing
4. Logs persist for historical review

## Current Behavior

1. User starts SDLC process via UI
2. Log viewer is empty (no output)
3. Process completes but user has no visibility
4. Log file exists but is 0 bytes

## Technical Requirements

### Option 1: Write to Stdout (Recommended)
- Modify `run_sdlc.py` to detect `--daemon` mode
- When in daemon mode, configure logging to write to stdout instead of files
- Keep file-based logging for non-daemon mode

### Option 2: Track Correct Log File
- Update `process_manager.py` to track the actual log file created by Python logging
- Modify log viewer to read from correct file path
- Handle multiple log files (SDLCManager, agents, etc.)

## Acceptance Criteria

- [ ] SDLC process logs appear in real-time in web UI log viewer
- [ ] All agent output is visible (Tanya, Cowboy, Developer, etc.)
- [ ] Logs show phase transitions (PRD → Tasks → Implementation)
- [ ] Logs are viewable both during execution and after completion
- [ ] No empty log files created
- [ ] Log file path stored in database is correct and readable

## Files to Modify

**Option 1:**
- `run_sdlc.py` - Add stdout logging when `--daemon` flag present
- `src/orchestrator.py` - Configure logging to stdout in daemon mode

**Option 2:**
- `src/web_server/process_manager.py` - Track actual log file path
- `src/web_server/app.py` - Update log retrieval logic

## Test Plan

1. Start SDLC process via web UI
2. Open log viewer immediately
3. Verify logs appear in real-time
4. Verify all agent output is visible
5. Verify logs persist after process completes
6. Verify log file is not empty (>0 bytes)

## Related Issues

- Issue #2: Web Server Bug Fixes (completed)
- Issue #1: Web Server Interface (completed)

## Labels

`bug`, `P0`, `logging`, `web-server`
