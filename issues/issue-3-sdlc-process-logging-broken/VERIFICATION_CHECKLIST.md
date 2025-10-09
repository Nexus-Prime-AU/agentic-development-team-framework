# Issue #3: SDLC Process Logging - Verification Checklist

## For Terry (Test Engineer)

This checklist ensures all aspects of the logging fix are working correctly.

---

## Pre-Testing Setup

### Environment Setup
- [ ] ANTHROPIC_API_KEY is set in environment
- [ ] Python 3.8+ installed
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] Web server can be started (`python -m src.web_server.app`)

### Test Data Setup
- [ ] Test project directory created with requirements/
- [ ] Sample requirements file exists
- [ ] Database is accessible
- [ ] Logs directory has write permissions

---

## Unit Tests

### Automated Test Suite
Run: `pytest tests/test_daemon_logging.py -v`

- [ ] `test_daemon_mode_uses_stdout` PASSED
- [ ] `test_non_daemon_mode_uses_files` PASSED
- [ ] `test_daemon_mode_log_format` PASSED
- [ ] `test_logging_capture_verification` PASSED
- [ ] `test_process_manager_integration` PASSED

**Expected:** All 5 tests pass
**If failed:** Check error messages, verify ANTHROPIC_API_KEY set

---

## Manual Testing - Daemon Mode

### Test 1: Basic Daemon Mode Output

**Command:**
```bash
cd /Users/shanespeering/Dev/dev\ team\ 1a
python run_sdlc.py \
  --project-path /path/to/test/project \
  --daemon \
  --max-turns 5 > daemon_test.log 2>&1
```

**Verification:**
- [ ] Command completes without error
- [ ] `daemon_test.log` file is created
- [ ] File size > 0 bytes
- [ ] Contains "Daemon mode enabled"
- [ ] Contains "[PHASE]" markers
- [ ] Contains "[AGENT]" markers
- [ ] Contains agent output ([Tanya], [Cowboy], etc.)
- [ ] Log format includes timestamps
- [ ] Log format includes log levels (INFO, ERROR)

**Expected log content:**
```
YYYY-MM-DD HH:MM:SS - __main__ - INFO - Daemon mode enabled - logging to stdout
YYYY-MM-DD HH:MM:SS - __main__ - INFO - SDLC Process Starting
YYYY-MM-DD HH:MM:SS - orchestrator - INFO - [PHASE] Requirements
YYYY-MM-DD HH:MM:SS - orchestrator - INFO - [AGENT] Tanya
```

### Test 2: Agent Output Capture

**Verification in daemon_test.log:**
- [ ] Contains "[Tanya]" output
- [ ] Contains "[Cowboy]" output
- [ ] Contains "[Developer]" output
- [ ] Multi-line agent output is properly logged
- [ ] No raw print() statements visible
- [ ] All output has proper timestamps

### Test 3: Error Handling

**Create a project with invalid requirements:**
```bash
mkdir -p /tmp/bad_project/requirements
echo "Invalid" > /tmp/bad_project/requirements/test.txt

python run_sdlc.py \
  --project-path /tmp/bad_project \
  --daemon > error_test.log 2>&1
```

**Verification:**
- [ ] Command exits with error code (non-zero)
- [ ] `error_test.log` contains error messages
- [ ] Error messages use [ERROR] level
- [ ] Traceback is included (if applicable)
- [ ] Error messages are readable

---

## Manual Testing - Non-Daemon Mode

### Test 4: CLI File Logging

**Command:**
```bash
python run_sdlc.py \
  --project-path /path/to/test/project \
  --max-turns 5
```

**Verification:**
- [ ] Command completes
- [ ] Console shows log output in real-time
- [ ] File `logs/SDLCManager.log` is created
- [ ] File size > 0 bytes
- [ ] Contains "File logging enabled"
- [ ] Contains all expected log content
- [ ] Console output matches file content

### Test 5: Help and Arguments

**Command:**
```bash
python run_sdlc.py --help
```

**Verification:**
- [ ] Help text displays correctly
- [ ] Shows --project-path (required)
- [ ] Shows --daemon (optional)
- [ ] Shows --git (optional)
- [ ] Shows --max-turns (optional)

---

## Web UI Integration Testing

### Test 6: Start Process via Web UI

**Steps:**
1. Start web server: `python -m src.web_server.app`
2. Open browser to `http://localhost:8000`
3. Create/select a project
4. Start SDLC process
5. Navigate to process detail page
6. Observe log viewer

**Verification:**
- [ ] Process starts successfully
- [ ] Log viewer appears on page
- [ ] Logs begin appearing within 5 seconds
- [ ] Logs update automatically (polling)
- [ ] Can see phase transitions
- [ ] Can see agent names
- [ ] Can see agent output
- [ ] Can scroll through logs
- [ ] Download button works
- [ ] Logs persist after page refresh

### Test 7: Log File Created by Web Server

**After starting process via web UI:**

**Verification:**
- [ ] Check database for process entry
- [ ] Database has `log_file_path` filled in
- [ ] Log file exists at that path
- [ ] Log file size > 0 bytes (NOT EMPTY!)
- [ ] Can read log file content
- [ ] Log file contains expected output

**Command to check:**
```bash
# Find log file path from database
sqlite3 src/web_server/database.db "SELECT log_file_path FROM process_executions ORDER BY created_at DESC LIMIT 1;"

# Check file size
ls -lh <log_file_path>

# View content
head -n 50 <log_file_path>
```

### Test 8: Multiple Concurrent Processes

**Steps:**
1. Start process A via web UI
2. Start process B via web UI (different project)
3. Check both log viewers

**Verification:**
- [ ] Process A has its own log file
- [ ] Process B has its own log file
- [ ] Log file names are unique (timestamp)
- [ ] Process A viewer shows only A's logs
- [ ] Process B viewer shows only B's logs
- [ ] No log interference between processes

---

## Edge Cases and Error Scenarios

### Test 9: Missing Requirements Directory

**Setup:**
```bash
mkdir -p /tmp/no_reqs/issues
python run_sdlc.py --project-path /tmp/no_reqs --daemon
```

**Verification:**
- [ ] Process fails gracefully
- [ ] Error message is clear
- [ ] Explains requirements directory is missing
- [ ] Exit code is non-zero

### Test 10: Invalid Project Path

**Command:**
```bash
python run_sdlc.py --project-path /nonexistent/path --daemon
```

**Verification:**
- [ ] Process fails immediately
- [ ] Error message: "Project path does not exist"
- [ ] No crash or unhandled exception
- [ ] Exit code is non-zero

### Test 11: Missing API Key

**Command:**
```bash
unset ANTHROPIC_API_KEY
python run_sdlc.py --project-path /tmp/test --daemon
```

**Verification:**
- [ ] Process fails before starting SDLC
- [ ] Error message: "ANTHROPIC_API_KEY environment variable not set"
- [ ] No API calls attempted
- [ ] Exit code is non-zero

**Cleanup:**
```bash
export ANTHROPIC_API_KEY="your-key"
```

---

## Performance Testing

### Test 12: Large Log Output

**Setup:**
Create a complex requirements file that generates lots of output

**Verification:**
- [ ] Logs stream continuously
- [ ] No buffering delays
- [ ] Log file grows as expected
- [ ] UI remains responsive
- [ ] No memory leaks
- [ ] Process completes successfully

### Test 13: Long-Running Process

**Setup:**
```bash
python run_sdlc.py \
  --project-path /complex/project \
  --daemon \
  --max-turns 100 > long_test.log 2>&1 &
```

**Verification:**
- [ ] Process runs in background
- [ ] Logs continue being written
- [ ] Can tail -f the log file
- [ ] No truncation or loss
- [ ] Process completes or can be killed cleanly

---

## Regression Testing

### Test 14: Backward Compatibility

**CLI Users:**
- [ ] Can run without --daemon flag
- [ ] Gets file-based logs as before
- [ ] Console output still visible
- [ ] No workflow disruption

**API:**
- [ ] Web server endpoints unchanged
- [ ] Database schema unchanged
- [ ] No breaking changes

---

## Cross-Platform Testing (if applicable)

### Test 15: macOS
- [ ] Daemon mode works
- [ ] File logging works
- [ ] Tests pass

### Test 16: Linux (if available)
- [ ] Daemon mode works
- [ ] File logging works
- [ ] Tests pass

### Test 17: Windows (if available)
- [ ] Daemon mode works
- [ ] File logging works
- [ ] Tests pass

---

## Documentation Verification

### Test 18: Documentation Accuracy

**Check each guide:**
- [ ] USAGE_GUIDE.md examples work as documented
- [ ] implementation.md technical details are accurate
- [ ] PRD success criteria all met
- [ ] IMPLEMENTATION_SUMMARY.md is complete

---

## Final Verification

### Success Criteria from PRD

From PRD FR-001 through FR-004:

- [ ] **FR-001:** SDLC process logs appear in web UI during execution ✅
- [ ] **FR-002:** `--daemon` flag enables stdout logging ✅
- [ ] **FR-003:** All agent output (Tanya, Cowboy, Developer, Colin) visible ✅
- [ ] **FR-004:** Historical logs accessible and not empty ✅

### Key Metrics

- [ ] 0% empty log files (was 100%)
- [ ] Log display latency < 5 seconds
- [ ] All agent outputs captured
- [ ] No breaking changes

---

## Test Results Summary

**Date Tested:** _______________
**Tested By:** Terry (Test Engineer)
**Environment:** _______________

### Overall Status
- [ ] All unit tests pass
- [ ] All manual tests pass
- [ ] All edge cases handled
- [ ] Documentation verified
- [ ] Success criteria met

### Issues Found
List any issues discovered:
1.
2.
3.

### Screenshots Required

**For Tony (QA Engineer):**
1. Screenshot of web UI log viewer showing real-time logs
2. Screenshot of terminal showing daemon mode output
3. Screenshot of log file with size > 0 bytes
4. Screenshot of all tests passing

### Recommendation
- [ ] **PASS** - Ready for QA validation (Tony)
- [ ] **FAIL** - Issues found, return to Cowboy for fixes

---

## Notes for Tony (QA Engineer)

After Terry completes testing and provides screenshots:

1. Review all test results
2. Verify screenshots show working features
3. Perform end-to-end QA testing
4. Test premium user experience aspects:
   - Log viewer UI/UX quality
   - Real-time update smoothness
   - Error message clarity
   - Overall user experience
5. Sign off if everything meets quality standards

---

**Test Plan Version:** 1.0
**Created:** 2025-10-09
**Issue:** #3 SDLC Process Logging Broken
