# Sub-Issue 3.1: Log Parser

**Parent Issue:** #1 - Web Server Interface
**Phase:** 3 - Log Integration
**Estimated Time:** 2 Claude hours
**Assigned To:** Developer

## Description

Build a robust log parser that extracts structured information from SDLC process log files, including current phase, active agent, turn usage, timing data, and completion status. The parser must handle incomplete logs (for running processes) and large log files efficiently.

## Technical requirements

**Log markers to parse:**

The framework will emit structured log markers:
- `[PHASE] <phase_name>` - Phase transitions
- `[AGENT] <agent_name>` - Agent starting work
- `[TIMING] agent=<name> task=<description> duration_ms=<ms>` - Timing data
- `[TURNS] used=<count> allocated=<total>` - Turn usage
- `[COMPLETE]` - Process completed successfully
- `[ERROR] <message>` - Error occurred
- `[STATUS] <message>` - General status updates

**Parser output structure:**
```python
{
  "current_phase": "Development",
  "current_agent": "Cowboy",
  "status": "running",  # running, complete, error
  "turns_used": 120,
  "turns_allocated": 200,
  "start_time": "2025-10-08T10:30:00Z",
  "end_time": None,
  "elapsed_ms": 930000,  # 15.5 minutes
  "agents": [
    {
      "name": "Tanya",
      "total_duration_ms": 120000,
      "task_count": 1
    },
    {
      "name": "Cowboy",
      "total_duration_ms": 450000,
      "task_count": 3
    }
  ],
  "phases": [
    {
      "name": "Requirements",
      "duration_ms": 120000,
      "agent": "Tanya"
    },
    {
      "name": "Planning",
      "duration_ms": 180000,
      "agent": "Cowboy"
    },
    {
      "name": "Development",
      "duration_ms": 630000,
      "agent": "Developer",
      "in_progress": True
    }
  ],
  "errors": [
    {
      "timestamp": "2025-10-08T10:35:00Z",
      "message": "Build failed - missing import"
    }
  ],
  "last_updated": "2025-10-08T10:45:30Z"
}
```

**Performance requirements:**
- Parse 100MB log file in under 100ms
- Use tail-based reading (last N lines for running processes)
- Cache parsed results, only re-parse new lines
- Track file position to avoid re-reading entire file

## Implementation details

**Efficient tail reading:**
```python
def read_log_tail(log_path: str, lines: int = 1000) -> list[str]:
    """Read last N lines efficiently"""
    with open(log_path, 'rb') as f:
        # Seek to end
        f.seek(0, os.SEEK_END)
        file_size = f.tell()

        # Estimate bytes per line
        buffer_size = lines * 200  # ~200 bytes per line
        if buffer_size > file_size:
            buffer_size = file_size

        # Seek back
        f.seek(max(0, file_size - buffer_size))
        lines = f.read().decode('utf-8', errors='ignore').splitlines()

        # Return last N lines
        return lines[-lines:]
```

**Incremental parsing:**
```python
class LogParser:
    def __init__(self, log_path: str):
        self.log_path = log_path
        self.last_position = 0
        self.cached_result = None

    def parse(self) -> dict:
        """Parse log file, only reading new lines"""
        # Check if file changed
        current_size = os.path.getsize(self.log_path)

        if current_size == self.last_position:
            # No new data
            return self.cached_result

        # Read new lines only
        with open(self.log_path, 'r') as f:
            f.seek(self.last_position)
            new_lines = f.readlines()
            self.last_position = f.tell()

        # Parse new lines and update cached result
        self._update_result(new_lines)
        return self.cached_result
```

**Regex patterns:**
```python
import re

PATTERNS = {
    'phase': re.compile(r'\[PHASE\]\s+(.+)'),
    'agent': re.compile(r'\[AGENT\]\s+(.+)'),
    'timing': re.compile(r'\[TIMING\]\s+agent=(\S+)\s+task=(.+?)\s+duration_ms=(\d+)'),
    'turns': re.compile(r'\[TURNS\]\s+used=(\d+)\s+allocated=(\d+)'),
    'complete': re.compile(r'\[COMPLETE\]'),
    'error': re.compile(r'\[ERROR\]\s+(.+)'),
}
```

## Parser algorithm

```python
def parse_log_file(log_path: str) -> dict:
    result = initialize_result()

    # Read log lines (tail for running processes)
    lines = read_log_tail(log_path) if is_running else read_full_log(log_path)

    for line in lines:
        # Extract timestamp
        timestamp = extract_timestamp(line)

        # Check for phase marker
        if match := PATTERNS['phase'].search(line):
            result['current_phase'] = match.group(1)
            # Add to phases list if new phase
            add_phase_transition(result, match.group(1), timestamp)

        # Check for agent marker
        if match := PATTERNS['agent'].search(line):
            result['current_agent'] = match.group(1)

        # Check for timing data
        if match := PATTERNS['timing'].search(line):
            agent = match.group(1)
            duration_ms = int(match.group(3))
            add_agent_timing(result, agent, duration_ms)

        # Check for turn usage
        if match := PATTERNS['turns'].search(line):
            result['turns_used'] = int(match.group(1))
            result['turns_allocated'] = int(match.group(2))

        # Check for completion
        if PATTERNS['complete'].search(line):
            result['status'] = 'complete'
            result['end_time'] = timestamp

        # Check for errors
        if match := PATTERNS['error'].search(line):
            result['errors'].append({
                'timestamp': timestamp,
                'message': match.group(1)
            })
            result['status'] = 'error'

    # Calculate elapsed time
    result['elapsed_ms'] = calculate_elapsed(result)

    return result
```

## Success criteria

- [ ] Parser extracts current phase from log
- [ ] Parser extracts current agent from log
- [ ] Parser extracts turn usage (used/allocated)
- [ ] Parser extracts all timing data by agent
- [ ] Parser aggregates timing data by phase
- [ ] Parser detects completion status
- [ ] Parser detects error status
- [ ] Parser extracts all error messages with timestamps
- [ ] Parser calculates elapsed time correctly
- [ ] Parser handles incomplete logs (running process)
- [ ] Parser handles empty log files
- [ ] Parser handles malformed log lines gracefully
- [ ] Parser handles missing timestamp in lines
- [ ] Parses 100MB file in under 100ms (tail mode)
- [ ] Tail reading gets last 1000 lines correctly
- [ ] Incremental parsing only reads new lines
- [ ] Cached results used when file unchanged
- [ ] File position tracking works correctly
- [ ] Parser handles file being written to (no crashes)
- [ ] Unicode/special characters handled correctly
- [ ] All timestamps in ISO 8601 format
- [ ] Result structure matches specification

## Testing notes

Terry should create tests that:
1. Create mock log files with known markers
2. Parse and verify phase extraction
3. Parse and verify agent extraction
4. Parse and verify timing data aggregation
5. Parse and verify turn counting
6. Parse and verify completion detection
7. Parse and verify error detection
8. Test with empty log file
9. Test with incomplete log (no completion marker)
10. Test with malformed lines
11. Test tail reading with large file (100MB+)
12. Test incremental parsing (add lines, re-parse)
13. Performance test: 100MB file in <100ms
14. Test concurrent access (reading while writing)

## Dependencies

- Sub-issue 3.2 (Framework Logging) - framework must emit structured logs
- Used by Sub-issue 2.1 (Dashboard UI) for display

## Files to create/modify

**Create:**
- `/web/server/log_parser.py` - Log parser implementation
- `/web/tests/test_log_parser.py` - Parser tests
- `/web/tests/fixtures/` - Mock log files for testing

**Modify:**
- `/web/server/app.py` - Use parser in `/api/projects` endpoint

## Notes

- Performance is critical - dashboard refreshes every 5 seconds
- Tail reading is essential for large logs
- Cache parsed results to avoid re-parsing unchanged files
- Handle concurrent access gracefully (file might be locked)
- Consider using `mmap` for very large files
- Regex patterns must be efficient (avoid catastrophic backtracking)
- Consider structured logging library (e.g., structlog) for future
