# Sub-Issue 1.2: Process Manager

**Parent Issue:** #1 - Web Server Interface
**Phase:** 1 - Foundation
**Estimated Time:** 2 Claude hours
**Assigned To:** Developer

## Description

Build the core process management system that can launch SDLC processes as background daemons, track their PIDs, kill them on demand, and validate their state. This is the heart of the web interface's ability to manage multiple concurrent projects.

## Technical requirements

**Process launcher:**
- Launch SDLC process using Python `subprocess.Popen`
- Run with `--daemon` flag for background execution
- Redirect stdout/stderr to dedicated log file
- Use process groups (setpgid) for reliable killing
- Capture and store PID immediately after launch
- Return unique process ID to caller

**Process killer:**
- Accept process ID and find corresponding PID
- Send SIGTERM to entire process group
- Verify process terminated within 5 seconds
- Handle case where PID no longer exists gracefully
- Clean up process metadata after killing

**Process validator:**
- Check if PID exists using `ps -p <pid>` command
- Works on macOS and Linux
- Returns boolean: process exists or not
- Used on startup to validate tracked processes

**Process metadata:**
- Each process tracked with:
  - Unique ID (UUID)
  - Project name (derived from directory)
  - Project path (absolute path)
  - PID (process ID)
  - PGID (process group ID)
  - Git enabled (boolean)
  - Max turns (integer)
  - Status (running/complete/error/killed)
  - Start time (ISO 8601 timestamp)
  - Log path (absolute path to log file)

## Implementation details

**Launch command:**
```bash
python run_sdlc.py <project_path> --max-turns <turns> [--no-git] --daemon
```

**Process group creation:**
```python
import os
import subprocess

def launch_process(project_path, max_turns, use_git):
    log_path = f"/logs/{project_name}_{timestamp}.log"
    cmd = ["python", "run_sdlc.py", project_path, "--max-turns", str(max_turns)]
    if not use_git:
        cmd.append("--no-git")
    cmd.append("--daemon")

    with open(log_path, "w") as log_file:
        process = subprocess.Popen(
            cmd,
            stdout=log_file,
            stderr=subprocess.STDOUT,
            start_new_session=True  # Creates new process group
        )

    return process.pid, log_path
```

**Killing with process group:**
```python
import os
import signal

def kill_process(pid):
    try:
        # Kill entire process group
        os.killpg(os.getpgid(pid), signal.SIGTERM)
        return True
    except ProcessLookupError:
        # Process already dead
        return False
```

## Directory structure

```
/web/server/
  process_manager.py    # Main process management module
/logs/                  # SDLC process logs
/web/tests/
  test_process_manager.py
```

## Success criteria

- [ ] Can launch SDLC process as background daemon
- [ ] Process PID is captured correctly
- [ ] Process continues running after function returns
- [ ] Log file is created and process writes to it
- [ ] Can kill process by PID successfully
- [ ] Killing process terminates all child processes (no orphans)
- [ ] Process validator correctly identifies running processes
- [ ] Process validator correctly identifies dead processes
- [ ] Works on macOS (primary target)
- [ ] Works on Linux (secondary target)
- [ ] Handles case where process exits before kill is called
- [ ] Handles case where PID is invalid/doesn't exist
- [ ] Process metadata structure includes all required fields
- [ ] Launch function returns unique process ID
- [ ] Log files written to `/logs/` directory with correct naming
- [ ] Process group ID (PGID) is tracked
- [ ] Can launch multiple processes simultaneously without conflicts

## Testing notes

Terry should create tests that:
1. Launch a mock SDLC process (use sleep command for testing)
2. Verify PID is captured
3. Verify process is running (check with ps)
4. Kill the process
5. Verify process is terminated
6. Verify no zombie processes remain
7. Test launching multiple processes
8. Test killing non-existent PID
9. Test process validator with running and dead PIDs

## Dependencies

- Sub-issue 1.1 (Web Server Foundation) - needs server context
- Requires modification to `run_sdlc.py` to accept `--daemon` flag

## Files to create/modify

**Create:**
- `/web/server/process_manager.py` - Process management logic
- `/web/tests/test_process_manager.py` - Process tests

**Modify:**
- `/run_sdlc.py` - Add `--daemon` flag support (background mode)
- `/web/server/app.py` - Integrate process manager with API endpoints

## Notes

- This is critical infrastructure - must be bulletproof
- Focus on reliability over features
- Process group killing prevents orphaned processes
- Test thoroughly on target platforms (macOS/Linux)
- Windows support can be added later if needed
- Consider using `psutil` library for cross-platform process management
