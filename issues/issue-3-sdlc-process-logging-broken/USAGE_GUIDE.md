# SDLC Logging System - Usage Guide

## Quick Start

### Running SDLC Process

**Via Web UI (Daemon Mode):**
```bash
# Web server automatically adds --daemon flag
# Just start a process through the UI - logs appear automatically
```

**Via Command Line (Non-Daemon Mode):**
```bash
python run_sdlc.py --project-path /path/to/project
```

**Via Command Line (Daemon Mode):**
```bash
python run_sdlc.py --project-path /path/to/project --daemon
```

## Command-Line Options

### Required Arguments

- `--project-path PATH` - Absolute path to the project directory

### Optional Arguments

- `--daemon` - Enable daemon mode (stdout logging)
- `--git` - Enable Git integration
- `--max-turns N` - Maximum conversation turns (default: 50)

### Examples

**Basic CLI Usage:**
```bash
python run_sdlc.py --project-path /Users/me/projects/myapp
```

**With Git Enabled:**
```bash
python run_sdlc.py \
  --project-path /Users/me/projects/myapp \
  --git
```

**Limited Turns for Testing:**
```bash
python run_sdlc.py \
  --project-path /Users/me/projects/myapp \
  --max-turns 10
```

**Daemon Mode (for scripts):**
```bash
python run_sdlc.py \
  --project-path /Users/me/projects/myapp \
  --daemon > process.log 2>&1 &
```

## Log Locations

### Daemon Mode

Logs written to **stdout** (captured by parent process)

**Web Server:**
- Location: `logs/{project_name}_{timestamp}.log`
- Access: Via web UI log viewer
- Format: Real-time streaming

**Manual Daemon Mode:**
- Location: Whatever you redirect to
- Example: `python run_sdlc.py --daemon > my_log.txt`

### Non-Daemon Mode

Logs written to **files**:
- Main log: `logs/SDLCManager.log`
- Also outputs to console (stdout)

## Log Format

### Standard Format

```
YYYY-MM-DD HH:MM:SS - module_name - LEVEL - message
```

### Example Output

```
2025-10-09 14:23:45 - __main__ - INFO - ================================================================================
2025-10-09 14:23:45 - __main__ - INFO - SDLC Process Starting
2025-10-09 14:23:45 - __main__ - INFO - ================================================================================
2025-10-09 14:23:45 - __main__ - INFO - Project Path: /Users/me/projects/myapp
2025-10-09 14:23:45 - __main__ - INFO - Max Turns: 50
2025-10-09 14:23:45 - __main__ - INFO - Git Enabled: False
2025-10-09 14:23:45 - __main__ - INFO - Daemon Mode: True
2025-10-09 14:23:45 - __main__ - INFO -
2025-10-09 14:23:45 - orchestrator - INFO - ================================================================================
2025-10-09 14:23:45 - orchestrator - INFO - [STATUS] Starting SDLC for issue #3
2025-10-09 14:23:45 - orchestrator - INFO - ================================================================================
2025-10-09 14:23:45 - orchestrator - INFO - [PHASE] Requirements
2025-10-09 14:23:45 - orchestrator - INFO - [AGENT] Tanya
2025-10-09 14:23:45 - orchestrator - INFO - Product Specialist (Tanya) - Creating PRD...
2025-10-09 14:23:50 - orchestrator - INFO - [Tanya] I'll create a comprehensive PRD for this issue.
2025-10-09 14:24:15 - orchestrator - INFO - [TIMING] agent=Tanya task="Create PRD" duration_ms=30000
```

## Understanding Log Output

### Phase Markers

Look for `[PHASE]` tags to track progress:
```
[PHASE] Requirements   - Tanya creating PRD
[PHASE] Planning       - Cowboy creating tasks
[PHASE] Development    - Developer implementing
[PHASE] Review         - Colin reviewing code
[PHASE] Complete       - All done!
```

### Agent Markers

Look for `[AGENT]` tags to see who's active:
```
[AGENT] Tanya      - Product Specialist
[AGENT] Cowboy     - Lead Developer
[AGENT] Developer  - Code implementer
[AGENT] Colin      - Code reviewer
```

### Agent Output

Agent thinking/actions are prefixed with agent name:
```
[Tanya] Analyzing requirements...
[Cowboy] Breaking down into 5 tasks...
[Developer] Implementing feature X...
[Colin] Code review: APPROVED
```

### Timing Information

Performance metrics appear as:
```
[TIMING] agent=Tanya task="Create PRD" duration_ms=30000
[TURNS] used=15 allocated=50
```

### Status Messages

Progress indicators:
```
[STATUS] Starting SDLC for issue #3
[STATUS] Skipping code review (git disabled)
[COMPLETE] SDLC finished successfully
```

### Errors

Errors are clearly marked:
```
[ERROR] SDLC Failed: Connection timeout
```

## Viewing Logs

### Web UI

1. Navigate to SDLC process detail page
2. Log viewer shows real-time updates
3. Auto-scrolls to latest content
4. Manually scroll up to read history

**Features:**
- Auto-refresh every 2-5 seconds
- Manual refresh button available
- Download log button
- Search within logs (browser Ctrl+F)

### Command Line

**Tail logs in real-time:**
```bash
tail -f logs/SDLCManager.log
```

**View last 100 lines:**
```bash
tail -n 100 logs/SDLCManager.log
```

**Search logs:**
```bash
grep "[ERROR]" logs/SDLCManager.log
grep "[Tanya]" logs/SDLCManager.log
grep "APPROVED" logs/SDLCManager.log
```

**Watch for specific agent:**
```bash
tail -f logs/SDLCManager.log | grep "\[Developer\]"
```

## Debugging

### Enable Verbose Logging

Currently all logging is at INFO level. To see more detail:

```python
# Edit run_sdlc.py temporarily
root_logger.setLevel(logging.DEBUG)  # Change from INFO
```

### Check Log Configuration

```bash
# Verify daemon mode
python run_sdlc.py --project-path /test --daemon 2>&1 | head -n 5
# Should see "Daemon mode enabled"

# Verify non-daemon mode
python run_sdlc.py --project-path /test | head -n 5
# Should see "File logging enabled"
```

### Common Issues

**Issue: No logs appearing**
```bash
# Check that run_sdlc.py exists and is executable
ls -la run_sdlc.py

# Try running directly
python run_sdlc.py --help
```

**Issue: Empty log file**
```bash
# Check file permissions
ls -lh logs/

# Check disk space
df -h

# Verify process is writing
lsof | grep SDLCManager.log
```

**Issue: Logs not in web UI**
```bash
# Check web server is passing --daemon flag
# Look in src/web_server/process_manager.py line ~179
grep "daemon" src/web_server/process_manager.py

# Check log file path in database matches actual file
```

## Advanced Usage

### Redirect to Custom Log File

```bash
python run_sdlc.py \
  --project-path /path/to/project \
  --daemon > /custom/path/my_log.log 2>&1
```

### Filter Specific Agent

```bash
# Only show Tanya's output
python run_sdlc.py --daemon | grep "\[Tanya\]"

# Only show errors
python run_sdlc.py --daemon | grep "\[ERROR\]"
```

### Monitor Multiple Processes

```bash
# Terminal 1
python run_sdlc.py --project-path /project1 --daemon > p1.log 2>&1 &

# Terminal 2
python run_sdlc.py --project-path /project2 --daemon > p2.log 2>&1 &

# Watch both
tail -f p1.log p2.log
```

### Log Analysis

```bash
# Count how many times each agent ran
grep -o "\[AGENT\] [A-Za-z]*" logs/SDLCManager.log | sort | uniq -c

# Find average task duration
grep "duration_ms" logs/SDLCManager.log | \
  grep -o "duration_ms=[0-9]*" | \
  cut -d= -f2 | \
  awk '{sum+=$1; count++} END {print sum/count}'

# Find all errors
grep "\[ERROR\]" logs/SDLCManager.log
```

## Environment Variables

### Required

- `ANTHROPIC_API_KEY` - API key for Claude

### Optional

None currently, but future enhancements may add:
- `SDLC_LOG_LEVEL` - Set log level (DEBUG, INFO, WARNING, ERROR)
- `SDLC_LOG_DIR` - Custom log directory
- `SDLC_LOG_FORMAT` - Custom log format

## Project Structure Requirements

For `run_sdlc.py` to work, project must have:

```
project/
├── requirements/       # Required: Contains requirements files
│   └── {issue}.txt
├── issues/            # Created automatically
├── logs/              # Created automatically
└── src/               # Your source code
```

### Minimum Requirements File

```
Title: My Feature
Description: What needs to be built

Success Criteria:
- Feature works
- Tests pass
```

## Tips and Best Practices

### For Web UI Users

1. **Use the log viewer** - It's designed for real-time monitoring
2. **Don't refresh constantly** - Logs auto-update every few seconds
3. **Download logs** - Use download button to save for later analysis
4. **Search effectively** - Use Ctrl+F to find specific agent output

### For CLI Users

1. **Use tail -f** - Don't cat large log files
2. **Grep for phases** - `grep "[PHASE]"` shows progress
3. **Monitor errors** - `grep "[ERROR]"` finds issues quickly
4. **Check timing** - `grep "[TIMING]"` shows performance

### For Developers

1. **Always use logging** - Never use print() in orchestrator
2. **Tag agent output** - Prefix with `[AgentName]`
3. **Use appropriate levels** - INFO for normal, WARNING for issues, ERROR for failures
4. **Log structured data** - Include context in log messages

## Troubleshooting Guide

### Symptom: Logs not appearing in web UI

**Possible Causes:**
1. Web server not restarted after deploying new code
2. ProcessManager not passing --daemon flag
3. Log file path in database incorrect
4. File permissions issue

**Solutions:**
```bash
# Restart web server
pkill -f "python -m src.web_server.app"
python -m src.web_server.app

# Check daemon flag
grep "daemon" src/web_server/process_manager.py

# Test manually
python run_sdlc.py --project-path /test --daemon
```

### Symptom: Tests failing

**Possible Causes:**
1. ANTHROPIC_API_KEY not set
2. Network issues
3. Timeout too short
4. Requirements directory missing

**Solutions:**
```bash
# Set API key
export ANTHROPIC_API_KEY="your-key"

# Run with verbose output
pytest tests/test_daemon_logging.py -v -s

# Skip slow tests
pytest tests/test_daemon_logging.py -v -m "not slow"
```

### Symptom: CLI mode not working

**Possible Causes:**
1. Missing dependencies
2. Python version too old
3. Project structure wrong

**Solutions:**
```bash
# Check Python version
python --version  # Should be 3.8+

# Check dependencies
pip list | grep -i anthropic

# Verify structure
ls -la requirements/ issues/ logs/
```

## FAQ

**Q: How do I change the log level?**
A: Currently hardcoded to INFO. Edit `run_sdlc.py` line 47 to change.

**Q: Can I use JSON log format?**
A: Not currently. Future enhancement planned.

**Q: Do logs contain sensitive data?**
A: Logs may contain your code and requirements. API keys are NOT logged.

**Q: How long are logs retained?**
A: Forever (no automatic deletion). Manual cleanup recommended.

**Q: Can I disable logging?**
A: No. Logging is essential for visibility and debugging.

**Q: Does daemon mode work on Windows?**
A: Should work, but not extensively tested. Report issues if found.

## Support

For issues or questions:
1. Check this guide first
2. Review implementation.md for technical details
3. Check test cases in test_daemon_logging.py
4. Review PRD for requirements

## Version

**Guide Version:** 1.0
**Last Updated:** 2025-10-09
**Applies to:** Issue #3 implementation
