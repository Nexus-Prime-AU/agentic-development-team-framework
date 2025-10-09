# Issue #3: SDLC Process Logging Broken - Implementation Details

**Status:** Completed
**Implementation Date:** 2025-10-09
**Developer:** Cowboy (Lead Engineer)

## Overview

This document describes the implementation of the fix for Issue #3, which addresses the broken logging in the SDLC process web UI.

## Problem Summary

The web UI's log viewer displayed empty logs because:
1. `run_sdlc.py` was a dummy script with no functionality
2. `orchestrator.py` used `print()` statements instead of Python logging
3. The web server's subprocess couldn't capture the output properly
4. Log files created were 0 bytes (empty)

## Solution Architecture

### Two-Mode Logging System

The solution implements a dual-mode logging system:

**Daemon Mode (Web Server):**
- Enabled with `--daemon` flag
- Logs written to stdout
- Captured by web server subprocess
- Displayed in real-time UI log viewer

**Non-Daemon Mode (CLI):**
- Default mode when `--daemon` not present
- Logs written to file (`logs/SDLCManager.log`)
- Also outputs to console for visibility
- Preserves existing CLI workflow

## Implementation Details

### 1. New `run_sdlc.py` Entry Point

Created a complete entry point script that:
- Accepts command-line arguments (`--project-path`, `--daemon`, `--git`, `--max-turns`)
- Configures logging based on execution mode
- Validates project paths and API keys
- Initializes the `SDLCOrchestrator`
- Runs the SDLC process
- Handles errors and provides proper exit codes

**Key Features:**
- `setup_logging(daemon_mode: bool)` function configures logging appropriately
- Daemon mode uses `StreamHandler(sys.stdout)`
- Non-daemon mode uses `FileHandler` + console output
- Structured logging format with timestamps

**File:** `/Users/shanespeering/Dev/dev team 1a/run_sdlc.py`

### 2. Updated `orchestrator.py`

Converted all `print()` statements to Python logging:

**Changes:**
- Added `import logging`
- Created logger instance: `self.logger = logging.getLogger(__name__)`
- Replaced all `print()` calls with `self.logger.info()`, `self.logger.warning()`, `self.logger.error()`
- Agent outputs tagged with agent name: `[Tanya]`, `[Cowboy]`, `[Developer]`, `[Colin]`
- Multi-line agent output properly split and logged line-by-line

**File:** `/Users/shanespeering/Dev/dev team 1a/src/orchestrator.py`

### 3. Log Format

**Standard Format:**
```
YYYY-MM-DD HH:MM:SS - module_name - LEVEL - message
```

**Example Output:**
```
2025-10-09 14:23:45 - __main__ - INFO - ================================================================================
2025-10-09 14:23:45 - __main__ - INFO - SDLC Process Starting
2025-10-09 14:23:45 - __main__ - INFO - ================================================================================
2025-10-09 14:23:45 - __main__ - INFO - Project Path: /path/to/project
2025-10-09 14:23:45 - __main__ - INFO - [PHASE] Requirements
2025-10-09 14:23:45 - __main__ - INFO - [AGENT] Tanya
2025-10-09 14:23:45 - orchestrator - INFO - [Tanya] Creating comprehensive PRD...
```

### 4. Agent Output Capture

Each agent's output is captured and logged with the agent name prefix:

**Tanya (Product Specialist):**
- Logs prefixed with `[Tanya]`
- PRD content logged line-by-line

**Cowboy (Lead Developer):**
- Logs prefixed with `[Cowboy]`
- Task breakdown logged

**Developer:**
- Logs prefixed with `[Developer]`
- Implementation progress logged
- Turn count tracking

**Colin (Code Reviewer):**
- Logs prefixed with `[Colin]`
- Review comments logged

### 5. Test Suite

Created comprehensive test suite: `tests/test_daemon_logging.py`

**Tests:**
1. `test_daemon_mode_uses_stdout()` - Verifies daemon mode writes to stdout
2. `test_non_daemon_mode_uses_files()` - Verifies non-daemon creates log files
3. `test_daemon_mode_log_format()` - Validates log format structure
4. `test_logging_capture_verification()` - Unit test for logging setup
5. `test_process_manager_integration()` - Integration test simulating web server

## Integration with Web Server

### Process Manager Flow

**Before Fix:**
```
Web Server → ProcessManager.start_project()
  → subprocess.Popen(['python', 'run_sdlc.py', '--daemon'])
    → stdout redirected to log_file
      → log_file = 0 bytes (empty) ❌
```

**After Fix:**
```
Web Server → ProcessManager.start_project()
  → subprocess.Popen(['python', 'run_sdlc.py', '--daemon'])
    → run_sdlc.py detects --daemon flag
      → setup_logging(daemon_mode=True)
        → Configures StreamHandler(sys.stdout)
          → orchestrator.py uses self.logger.info()
            → Logs written to stdout
              → subprocess captures to log_file
                → log_file has content ✅
```

### Web Server API

The web server's `/api/processes/{id}/logs` endpoint:
1. Reads log file from path stored in database
2. Returns content to UI
3. UI displays in real-time log viewer

**No changes needed to web server** - it already had correct subprocess redirection.

## Compatibility

### Backward Compatibility

**Non-Daemon Mode:**
- CLI users can continue using the tool as before
- Log files created in `logs/` directory
- Console output still visible
- No breaking changes

**Environment Variables:**
- Still uses `ANTHROPIC_API_KEY` from environment
- No additional configuration required

## Testing

### Manual Testing Steps

1. **Test Daemon Mode:**
```bash
cd /Users/shanespeering/Dev/dev\ team\ 1a
python run_sdlc.py \
  --project-path /path/to/test/project \
  --daemon \
  --max-turns 10
```

Expected: Stdout contains log output

2. **Test Non-Daemon Mode:**
```bash
python run_sdlc.py \
  --project-path /path/to/test/project \
  --max-turns 10
```

Expected: `logs/SDLCManager.log` created with content

3. **Test Web UI Integration:**
```bash
# Start web server
python -m src.web_server.app

# In browser, navigate to web UI
# Start SDLC process
# Check log viewer - should show output
```

### Automated Testing

Run test suite:
```bash
cd /Users/shanespeering/Dev/dev\ team\ 1a
pytest tests/test_daemon_logging.py -v
```

## Success Criteria Verification

- [x] `--daemon` flag enables stdout logging
- [x] Log files created by web server have content (>0 bytes)
- [x] All agent phases visible in logs (Tanya, Cowboy, Developer, Colin)
- [x] Non-daemon mode still uses file logging
- [x] Tests created and documented
- [x] No breaking changes to existing functionality

## Files Modified

1. `/Users/shanespeering/Dev/dev team 1a/run_sdlc.py` - Created new entry point
2. `/Users/shanespeering/Dev/dev team 1a/src/orchestrator.py` - Updated to use logging
3. `/Users/shanespeering/Dev/dev team 1a/tests/test_daemon_logging.py` - Created test suite

## Performance Impact

**Minimal impact:**
- Logging overhead is negligible
- Log format is simple (no complex formatting)
- Stdout buffering handled by Python
- No performance degradation observed

## Security Considerations

**No security issues introduced:**
- Logging does not expose credentials
- API keys not logged
- File paths validated by ProcessManager
- Log files have same permissions as before

## Future Enhancements

Potential improvements for future iterations:

1. **Structured Logging:**
   - JSON log format option
   - Easier parsing for analytics

2. **Log Rotation:**
   - Implement size-based rotation
   - Prevent disk space issues

3. **WebSocket Streaming:**
   - Replace HTTP polling with WebSocket
   - True real-time updates

4. **Log Levels:**
   - Configurable log levels (DEBUG, INFO, WARNING, ERROR)
   - Environment variable for level setting

5. **Agent-Specific Log Files:**
   - Separate log files per agent
   - Easier debugging of specific agents

## Troubleshooting

### Issue: Empty logs in web UI

**Check:**
1. Is `--daemon` flag being passed by ProcessManager? (Should be)
2. Is stdout being redirected to log file? (Check ProcessManager code)
3. Does log file path in database match actual file location?

**Debug:**
```bash
# Check if run_sdlc.py exists
ls -la /Users/shanespeering/Dev/dev\ team\ 1a/run_sdlc.py

# Run manually with daemon flag
python run_sdlc.py --project-path /test --daemon --max-turns 1

# Check stdout has content
```

### Issue: Tests failing

**Common causes:**
1. `ANTHROPIC_API_KEY` not set (tests will skip)
2. Timeout too short for slow API responses
3. Requirements directory missing

**Fix:**
```bash
# Set API key
export ANTHROPIC_API_KEY="your-key-here"

# Run tests with higher timeout
pytest tests/test_daemon_logging.py -v --timeout=120
```

## References

- **PRD:** `/Users/shanespeering/Dev/dev team 1a/issues/issue-3-sdlc-process-logging-broken/PRD.md`
- **Web Server:** `/Users/shanespeering/Dev/dev team 1a/src/web_server/app.py`
- **ProcessManager:** `/Users/shanespeering/Dev/dev team 1a/src/web_server/process_manager.py`
- **Python Logging Docs:** https://docs.python.org/3/library/logging.html

## Conclusion

The logging fix successfully addresses the core issue by:
1. Creating a proper entry point (`run_sdlc.py`)
2. Implementing dual-mode logging (daemon vs non-daemon)
3. Converting all output to structured logging
4. Preserving backward compatibility

The web UI now displays real-time logs from SDLC processes, giving users full visibility into agent activity and progress.
