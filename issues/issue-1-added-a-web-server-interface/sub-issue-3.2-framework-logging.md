# Sub-Issue 3.2: Framework Structured Logging

**Parent Issue:** #1 - Web Server Interface
**Phase:** 3 - Log Integration
**Estimated Time:** 2 Claude hours
**Assigned To:** Developer

## Description

Modify the SDLC framework to emit structured log markers that the web interface can parse. This includes phase transitions, agent activity, timing data, turn usage, and completion status. The framework must emit these markers without breaking existing functionality.

## Technical requirements

**Log markers to implement:**

1. **Phase transitions**
   ```
   [PHASE] Requirements
   [PHASE] Planning
   [PHASE] Development
   [PHASE] Review
   [PHASE] Testing
   [PHASE] QA
   [PHASE] Complete
   ```

2. **Agent activity**
   ```
   [AGENT] Tanya
   [AGENT] Cowboy
   [AGENT] Developer
   [AGENT] Colin
   [AGENT] Terry
   [AGENT] Tony
   ```

3. **Timing data**
   ```
   [TIMING] agent=Tanya task="Create PRD" duration_ms=120000
   [TIMING] agent=Developer task="Implement feature X" duration_ms=450000
   ```

4. **Turn usage**
   ```
   [TURNS] used=120 allocated=200
   ```

5. **Completion status**
   ```
   [COMPLETE] SDLC finished successfully
   [ERROR] Build failed: missing import
   ```

6. **General status**
   ```
   [STATUS] Starting requirements analysis
   [STATUS] Building project
   [STATUS] Running tests
   ```

## Implementation locations

**1. Orchestrator (src/orchestrator.py)**

Modify `SDLCOrchestrator.run_sdlc()`:
```python
async def run_sdlc(self, issue_number: str):
    print(f"[STATUS] Starting SDLC for issue #{issue_number}")
    start_time = time.time()

    try:
        print(f"[PHASE] Requirements")
        await self._phase_create_prd(issue_number)

        print(f"[PHASE] Planning")
        await self._phase_create_tasks(issue_number)

        print(f"[PHASE] Development")
        await self._phase_implement_code(issue_number)

        if self.use_git:
            print(f"[PHASE] Review")
            await self._phase_code_review(issue_number)

        print(f"[PHASE] Complete")
        print(f"[COMPLETE] SDLC finished successfully")

    except Exception as e:
        print(f"[ERROR] {str(e)}")
        raise
```

**2. Phase timing wrapper**

Add timing decorator:
```python
import time
import functools

def log_timing(agent_name: str, task_description: str):
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            print(f"[AGENT] {agent_name}")
            start = time.time()
            try:
                result = await func(*args, **kwargs)
                duration_ms = int((time.time() - start) * 1000)
                print(f"[TIMING] agent={agent_name} task=\"{task_description}\" duration_ms={duration_ms}")
                return result
            except Exception as e:
                duration_ms = int((time.time() - start) * 1000)
                print(f"[TIMING] agent={agent_name} task=\"{task_description}\" duration_ms={duration_ms}")
                raise
        return wrapper
    return decorator

# Usage:
@log_timing("Tanya", "Create PRD")
async def _phase_create_prd(self, issue_number: str):
    # existing code
    pass
```

**3. Turn tracking**

Modify agent invocations to track turns:
```python
async def _phase_implement_code(self, issue_number: str):
    turns_used = 0
    turns_allocated = self.max_turns

    async with ClaudeSDKClient(options=config) as client:
        await client.query(prompt)

        async for message in client.receive_response():
            if isinstance(message, AssistantMessage):
                # Count turns
                turns_used += 1
                print(f"[TURNS] used={turns_used} allocated={turns_allocated}")

                # Process message
                for block in message.content:
                    if isinstance(block, TextBlock):
                        print(block.text, end='', flush=True)
```

**4. Daemon mode support**

Modify `run_sdlc.py` to accept `--daemon` flag:
```python
def main():
    # Parse arguments
    parser = argparse.ArgumentParser()
    parser.add_argument('target_dir')
    parser.add_argument('--no-git', action='store_true')
    parser.add_argument('--issue', type=str)
    parser.add_argument('--max-turns', type=int, default=50)
    parser.add_argument('--daemon', action='store_true', help='Run in background')
    args = parser.parse_args()

    if args.daemon:
        # Daemonize: detach from terminal
        if os.fork() > 0:
            sys.exit(0)  # Parent exits
        # Child continues
        os.setsid()  # Create new session
        if os.fork() > 0:
            sys.exit(0)  # First child exits
        # Second child is daemon

        # Redirect stdio to /dev/null
        sys.stdout.flush()
        sys.stderr.flush()
        with open(os.devnull, 'r') as devnull:
            os.dup2(devnull.fileno(), sys.stdin.fileno())

        # stdout/stderr will be redirected by process manager

    # Run SDLC
    anyio.run(main())
```

## Logging format specification

**Timestamp format:**
- All logs should include ISO 8601 timestamp
- Format: `2025-10-08T10:30:45.123Z` or `2025-10-08 10:30:45.123`

**Log line format:**
```
[TIMESTAMP] [MARKER] content
2025-10-08 10:30:45.123 [PHASE] Requirements
2025-10-08 10:31:12.456 [AGENT] Tanya
2025-10-08 10:33:15.789 [TIMING] agent=Tanya task="Create PRD" duration_ms=120000
```

**Implementation:**
```python
import datetime

def log(marker: str, content: str):
    timestamp = datetime.datetime.now().isoformat(timespec='milliseconds')
    print(f"{timestamp} [{marker}] {content}")

# Usage:
log("PHASE", "Requirements")
log("AGENT", "Tanya")
log("TIMING", 'agent=Tanya task="Create PRD" duration_ms=120000')
```

## Success criteria

- [ ] Orchestrator emits `[PHASE]` marker for each phase transition
- [ ] Orchestrator emits `[AGENT]` marker when agent starts work
- [ ] Each phase emits `[TIMING]` marker with duration
- [ ] Developer phase emits `[TURNS]` marker periodically
- [ ] Successful completion emits `[COMPLETE]` marker
- [ ] Errors emit `[ERROR]` marker with message
- [ ] All markers include timestamp
- [ ] Markers do not break existing log output
- [ ] Daemon mode (`--daemon` flag) works correctly
- [ ] Daemon process detaches from terminal
- [ ] Daemon stdout redirected to log file (by process manager)
- [ ] Markers are on separate lines (not inline with other text)
- [ ] Timing is accurate (real Claude time in milliseconds)
- [ ] Turn counting is accurate
- [ ] Log parser can successfully parse emitted logs
- [ ] Existing functionality unchanged (backward compatible)
- [ ] Framework works with and without daemon mode

## Testing notes

Terry should create tests that:
1. Run SDLC with minimal project
2. Capture log output
3. Verify all expected markers present
4. Verify timing data is reasonable
5. Verify turn counting matches actual usage
6. Verify completion marker present on success
7. Verify error marker present on failure
8. Test daemon mode launches correctly
9. Test daemon mode detaches from terminal
10. Test log parsing works with emitted logs

## Dependencies

- Sub-issue 3.1 (Log Parser) - parser must understand these markers
- Sub-issue 1.2 (Process Manager) - launches with --daemon flag

## Files to create/modify

**Modify:**
- `/run_sdlc.py` - Add `--daemon` flag support
- `/src/orchestrator.py` - Add log markers and timing
- `/src/agents/agent_configs.py` - Add timing wrappers if needed

**Create:**
- `/src/logging_utils.py` - Logging helper functions
- `/tests/test_logging.py` - Test log marker emission

## Implementation notes

**Timing accuracy:**
- Use `time.time()` for wall-clock time
- Use `time.perf_counter()` for precise timing
- Convert to milliseconds for consistency
- Round to nearest millisecond

**Turn counting:**
- Track turns in client message loop
- Emit update every 10 turns to avoid log spam
- Emit final count at phase completion

**Error handling:**
- Emit ERROR marker but still raise exception
- Include full error message in marker
- Don't break existing error handling

**Backward compatibility:**
- Markers should be additive (not breaking)
- Framework should work without web interface
- Console output should remain readable

## Example log output

```
2025-10-08 10:30:00.000 [STATUS] Starting SDLC for issue #1
2025-10-08 10:30:00.100 [PHASE] Requirements
2025-10-08 10:30:00.200 [AGENT] Tanya
Product Specialist (Tanya) - Creating PRD...
... (existing log output) ...
2025-10-08 10:32:00.300 [TIMING] agent=Tanya task="Create PRD" duration_ms=120100
2025-10-08 10:32:00.400 [PHASE] Planning
2025-10-08 10:32:00.500 [AGENT] Cowboy
Lead Developer (Cowboy) - Creating tasks...
... (existing log output) ...
2025-10-08 10:35:00.600 [TIMING] agent=Cowboy task="Create tasks" duration_ms=180100
2025-10-08 10:35:00.700 [PHASE] Development
2025-10-08 10:35:00.800 [AGENT] Developer
Developer - Implementing code...
2025-10-08 10:37:00.900 [TURNS] used=10 allocated=200
... (existing log output) ...
2025-10-08 10:45:00.100 [TURNS] used=120 allocated=200
2025-10-08 10:45:00.200 [TIMING] agent=Developer task="Implement code" duration_ms=600000
2025-10-08 10:45:00.300 [PHASE] Complete
2025-10-08 10:45:00.400 [COMPLETE] SDLC finished successfully
```

## Notes

- Keep markers simple and parseable
- Use consistent formatting for all markers
- Timing should reflect real Claude execution time
- Don't over-log - balance detail vs. noise
- Consider using Python logging module instead of print
- Ensure thread-safety if multiple agents run concurrently
