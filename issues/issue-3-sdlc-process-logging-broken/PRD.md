# Product Requirements Document: SDLC Process Logging Visibility

**Document version:** 1.0
**Product:** Autonomous SDLC Agent Framework - Logging System
**Issue:** #3 - SDLC Process Logging Broken
**Priority:** P0 (Critical)
**Author:** Tanya (Product Analyst)
**Date:** 2025-10-09

## Product overview

### Document title and version

SDLC Process Logging Visibility Enhancement - Version 1.0

### Product summary

The Autonomous SDLC Agent Framework currently suffers from a critical logging architecture mismatch that renders the web UI's log viewer non-functional. While SDLC processes execute successfully in the background, users have zero visibility into agent activity, progress, or errors because the Python logging module writes to separate log files rather than the stdout stream that the web server expects to capture. This PRD addresses the architectural fix needed to restore real-time log visibility and enable users to monitor their SDLC processes effectively.

## Goals

### Business goals

- Restore user confidence in the product by making SDLC processes visible and transparent
- Reduce support burden from users reporting "broken" processes that actually succeed
- Enable users to debug their own issues through accessible log output
- Demonstrate production-readiness with proper observability infrastructure
- Maintain competitive advantage by showing real-time agent orchestration

### User goals

- See real-time progress as agents work through SDLC phases
- Understand what each agent (Tanya, Cowboy, Developer, etc.) is doing
- Debug failures and errors when processes don't complete successfully
- Review historical logs to understand past SDLC executions
- Gain confidence that the system is working when processes are running
- Learn how the autonomous SDLC workflow operates through observable output

### Non-goals

- Creating a new logging framework from scratch
- Adding log analytics or advanced search capabilities (future enhancement)
- Modifying agent behavior or output format
- Creating separate log viewers for different agent types
- Implementing log streaming over WebSocket (can use existing HTTP polling)
- Changing the underlying Python logging infrastructure

## User personas

### Key user types

**Primary persona: Developer using autonomous SDLC**
- Triggers SDLC processes via web UI
- Needs to monitor progress in real-time
- Wants to debug when issues occur
- Reviews logs to understand agent decisions

**Secondary persona: Engineering manager**
- Oversees multiple SDLC processes
- Needs visibility into team's autonomous workflows
- Reviews historical logs for process improvement
- Validates that processes complete successfully

**Tertiary persona: Framework administrator**
- Deploys and maintains the SDLC framework
- Troubleshoots infrastructure issues
- Needs access to detailed logs for debugging
- Monitors system health and performance

### Basic persona details

**Developer (Primary)**
- Technical skill: High
- Frequency of use: Daily
- Primary concern: "Is my SDLC process working?"
- Pain point: Cannot see what's happening during execution

**Engineering Manager (Secondary)**
- Technical skill: Medium to High
- Frequency of use: Several times per week
- Primary concern: "Are autonomous processes reliable?"
- Pain point: No audit trail for completed processes

**Administrator (Tertiary)**
- Technical skill: Very High
- Frequency of use: As needed for troubleshooting
- Primary concern: "Is the system healthy?"
- Pain point: Cannot diagnose issues without log access

### Role-based access

All authenticated users can:
- View logs for SDLC processes they initiated
- Access real-time log streams during execution
- Review historical logs for their own processes

Administrator users can:
- View logs for all SDLC processes across all users
- Access system-level logs and infrastructure logs
- Configure logging levels and retention policies

## Functional requirements

### High priority (P0)

**FR-001: Real-time log visibility in web UI**
- SDLC process logs must appear in the web UI log viewer during execution
- Logs must update in real-time as agents produce output
- All agent output (Tanya, Cowboy, Developer, Colin, Terry, Tony) must be visible

**FR-002: Stdout logging in daemon mode**
- When `run_sdlc.py` runs with `--daemon` flag, it must write logs to stdout
- Stdout output must include all logging that normally goes to file-based logs
- Non-daemon mode must continue using file-based logging for backward compatibility

**FR-003: Complete log capture**
- Log viewer must display all output from the SDLC orchestrator
- Agent handoffs and phase transitions must be visible
- Error messages and stack traces must be captured

**FR-004: Historical log access**
- Completed SDLC processes must have persistent, readable logs
- Log file paths stored in database must point to files with actual content
- Users must be able to retrieve logs for past processes

### Medium priority (P1)

**FR-005: Log file integrity**
- No empty (0-byte) log files should be created
- Log files must be created with appropriate permissions
- Log rotation must not interfere with active log viewing

**FR-006: Agent output differentiation**
- Log output should indicate which agent produced each line
- Phase transitions should be clearly marked
- Timestamps should be included for all log entries

**FR-007: Error visibility**
- Errors and exceptions must be prominently visible in logs
- Stack traces must be complete and readable
- Critical errors should be distinguishable from warnings

### Low priority (P2)

**FR-008: Log formatting consistency**
- Log format should be consistent across all agents
- Multi-line output (like PRDs) should be properly formatted
- Code snippets in logs should preserve formatting

**FR-009: Performance optimization**
- Log streaming should not significantly impact process performance
- Large log files should be efficiently retrievable
- Log polling interval should balance freshness and server load

## User experience

### Entry points

**Primary entry point: SDLC process view**
- User navigates to SDLC process detail page after starting a process
- Log viewer component is displayed prominently
- Real-time logs begin appearing immediately

**Secondary entry point: Process history**
- User views list of past SDLC processes
- Clicks on a completed process to view details
- Log viewer shows historical logs for that execution

**Tertiary entry point: Direct log file access**
- Administrator accesses log files directly on filesystem
- Useful for debugging infrastructure issues
- Should work seamlessly with UI-based log viewing

### Core experience

**Starting a process**
1. User clicks "Start SDLC Process" in web UI
2. Process page loads with log viewer visible
3. Within seconds, logs begin appearing showing "Engineering Manager starting SDLC"
4. User sees Tanya agent being invoked to create PRD
5. Log viewer auto-scrolls as new content arrives

**Monitoring progress**
1. User watches log output to see which phase is active
2. Clear indicators show agent handoffs (Tanya → Cowboy → Developer)
3. User can pause auto-scroll to read specific sections
4. Refresh button available to force log update

**Reviewing completion**
1. Process completes and shows "Completed" status
2. Full log remains accessible in viewer
3. User can scroll through entire execution history
4. Log file path stored correctly for future access

### Advanced features

**Multi-agent output tracking**
- Logs clearly indicate which agent is active
- Concurrent agent activities are properly interleaved
- Agent initialization and termination are logged

**Error debugging workflow**
- User sees error occur in real-time logs
- Stack trace is complete and readable
- User can identify which agent and which phase failed
- Context around error is preserved in logs

**Historical analysis**
- User compares logs from multiple SDLC runs
- Can identify patterns in successful vs failed processes
- Logs provide audit trail for compliance

### UI/UX highlights

**Log viewer component**
- Monospace font for readability
- Auto-scroll with manual override
- Line numbers for reference
- Timestamp display toggle
- Agent name highlighting with color coding

**Status indicators**
- "Streaming" indicator when logs are actively updating
- "Completed" state when process finishes
- "Error" state if process fails
- Line count and file size display

**Responsive behavior**
- Log viewer works on desktop and tablet
- Mobile view shows condensed log format
- Infinite scroll for very large log files
- Search/filter capability (future enhancement)

## Narrative

As a developer working with the autonomous SDLC framework, I start a new process to build a feature from my requirements file. I immediately navigate to the process detail page where I see a clean, terminal-like log viewer. Within moments, log lines begin appearing—first the Engineering Manager initializing, then Tanya starting her PRD analysis. I watch as Tanya processes my requirements, and the log shows her creating the comprehensive product requirements document. The handoff to Cowboy is clearly marked, and I can see him breaking down the PRD into discrete engineering tasks. Each agent's output is prefixed with their name, making it easy to follow the workflow. When Cowboy assigns a task to the Developer agent, I see the actual code being written scroll by in the logs. Colin's code review comments appear, followed by the Developer's fixes. Terry creates test cases, and Tony executes the final QA validation. Throughout this entire process, I never once wonder "is this working?" because I can see everything happening in real-time. When an error occurs during testing, I immediately spot it in the logs, understand what went wrong, and can file a targeted bug report. After the process completes, I can revisit these same logs days later to understand exactly what the autonomous system built and how it made its decisions.

## Success metrics

### User-centric metrics

**Visibility satisfaction**
- 100% of SDLC processes show logs in UI (up from 0% currently)
- User can see output within 5 seconds of process start
- All agent outputs are visible (Tanya, Cowboy, Developer, Colin, Terry, Tony)
- Phase transitions clearly visible in 100% of processes

**Debugging effectiveness**
- Users can identify error location within 30 seconds of failure
- Complete stack traces visible for all exceptions
- 90% reduction in "process appears broken" support requests

**Confidence and trust**
- User can confirm process is working within first 10 seconds
- No confusion about whether process is running or stalled
- Historical logs accessible for 100% of completed processes

### Business metrics

**Support burden reduction**
- 80% reduction in support tickets about "broken" logging
- Users can self-serve for process debugging
- Average time to resolve user issues decreases by 50%

**Product reliability perception**
- Users rate the product as "production-ready" vs "prototype"
- Increased user retention due to transparency
- Higher adoption rate for autonomous SDLC features

### Technical metrics

**Log capture completeness**
- 0% empty log files (currently 100% are empty)
- Log file size > 0 bytes for all processes
- All agent outputs captured in log stream

**Performance metrics**
- Log display latency < 2 seconds
- No measurable impact on SDLC process performance
- Log polling does not exceed 5% CPU overhead

**System reliability**
- No log file corruption
- 100% log persistence after process completion
- Correct log file paths stored in database

## Technical considerations

### Integration points

**Web server integration**
- `process_manager.py` spawns subprocess and redirects stdout/stderr
- Currently captures subprocess stdout to log file
- Log file path stored in `ProcessExecution` database table
- `/api/processes/{id}/logs` endpoint serves log content to UI

**SDLC orchestrator integration**
- `run_sdlc.py` is entry point for SDLC processes
- Accepts `--daemon` flag to indicate background execution
- Uses `SDLCOrchestrator` class from `src/orchestrator.py`
- Currently uses Python logging module with file handlers

**Agent framework integration**
- Each agent creates its own log file (e.g., `Agent.cowboy.log`)
- Agents use standard Python logging
- Agent output includes structured information (decisions, artifacts, handoffs)

### Data storage and privacy

**Log file storage**
- Logs stored on filesystem in working directory
- Currently: separate files per agent (`SDLCManager.log`, `Agent.*.log`)
- Proposed: single stdout stream captured to one file per process
- File naming convention: `{project_name}_{timestamp}.log`

**Database tracking**
- `ProcessExecution` table has `log_file_path` column
- Must store correct path to file with actual content
- Path must be accessible to web server process

**Privacy considerations**
- Logs may contain sensitive code and requirements
- Access control based on process ownership
- No PII expected in logs, but code is proprietary
- Log retention policy needed (future consideration)

### Scalability and performance

**Current limitations**
- Multiple log files make aggregation difficult
- File-based logging doesn't scale to distributed systems
- HTTP polling for log updates creates server load

**Proposed approach (Option 1)**
- Single stdout stream per process is simpler to manage
- Web server already has subprocess stdout redirect in place
- Minimal changes needed to existing architecture

**Performance considerations**
- Log files can grow large (100KB+ observed)
- Need efficient tail-reading for real-time display
- Consider log rotation for very long processes
- Polling interval balances freshness vs load

**Scalability path**
- Current solution works for single-server deployment
- Future: Consider log aggregation service for multi-server
- Future: WebSocket streaming for true real-time (vs polling)

### Potential challenges

**Challenge 1: Logging configuration complexity**
- Python logging is configured globally per process
- Need to detect daemon mode and configure appropriately
- Must not break existing file-based logging for non-daemon use

**Mitigation:**
- Add explicit daemon mode detection in `run_sdlc.py`
- Use conditional logging configuration
- Test both daemon and non-daemon modes thoroughly

**Challenge 2: Agent log isolation**
- Agents currently create separate log files
- Merging all output to stdout may lose agent-specific context
- Need to preserve which agent produced each log line

**Mitigation:**
- Ensure agent name is included in log format
- Use structured logging with agent identifier
- Test that agent handoffs are clearly visible

**Challenge 3: Multi-line output formatting**
- PRDs, code snippets, and stack traces span multiple lines
- Stdout logging must preserve formatting
- Log viewer must render multi-line output correctly

**Mitigation:**
- Test with actual PRD output (known to be multi-line)
- Ensure log format preserves newlines and indentation
- Verify UI log viewer handles multi-line entries

**Challenge 4: Backward compatibility**
- Existing processes may expect file-based logs
- Direct filesystem access to agent logs may be needed
- Cannot break existing tooling or scripts

**Mitigation:**
- Only change behavior when `--daemon` flag is present
- Maintain file-based logging for non-daemon mode
- Document the two logging modes clearly

## Milestones and sequencing

### Project estimate

**Total effort:** 8-12 hours (Claude time)
**Team size:** 3 agents (Cowboy, Developer, Terry)
**Timeline:** 1 sprint (1-2 days wall time)

### Suggested phases

**Phase 1: Analysis and design (2 hours)**
- Cowboy reviews current logging architecture
- Cowboy evaluates Option 1 vs Option 2 implementation
- Cowboy creates technical design document
- Decision: Proceed with Option 1 (stdout logging)

**Phase 2: Core implementation (4 hours)**
- Developer modifies `run_sdlc.py` to detect `--daemon` flag
- Developer updates `SDLCOrchestrator` to configure stdout logging in daemon mode
- Developer ensures agent logs route to stdout when in daemon mode
- Developer tests with actual SDLC process to verify output

**Phase 3: Integration testing (3 hours)**
- Terry creates test cases for both daemon and non-daemon modes
- Terry verifies logs appear in web UI during live process
- Terry tests with multiple agent handoffs
- Terry validates error visibility in logs

**Phase 4: QA validation (3 hours)**
- Tony executes full SDLC process via web UI
- Tony verifies real-time log visibility
- Tony tests historical log access
- Tony validates no empty log files created
- Tony provides screenshots of working log viewer

**Dependencies:**
- Web server must be running and functional (Issue #2 complete)
- Database must be accessible with `ProcessExecution` table
- All agents must be properly configured and loadable

**Risk areas:**
- Python logging configuration is global and may affect other components
- Agent output format may not be stdout-friendly
- Large log files may cause UI performance issues

## User stories

### US-001: Real-time log viewing

**Description:**
As a developer, I want to see logs appear in real-time as my SDLC process runs so that I can monitor progress and confirm the system is working.

**Acceptance criteria:**
- Given I start an SDLC process via the web UI
- When I view the process detail page
- Then I see log output appear within 5 seconds
- And new log lines continue to appear as agents work
- And the log viewer auto-scrolls to show the latest output

### US-002: Complete agent output visibility

**Description:**
As a developer, I want to see output from all agents (Tanya, Cowboy, Developer, Colin, Terry, Tony) so that I can understand what each agent is doing during the SDLC workflow.

**Acceptance criteria:**
- Given an SDLC process is running
- When I view the log output
- Then I see log lines from the Engineering Manager
- And I see log lines from Tanya creating the PRD
- And I see log lines from Cowboy breaking down tasks
- And I see log lines from Developer implementing code
- And I see log lines from Colin reviewing code
- And I see log lines from Terry creating tests
- And I see log lines from Tony performing QA
- And each log line clearly indicates which agent produced it

### US-003: Phase transition visibility

**Description:**
As a developer, I want to see clear indicators when the SDLC process transitions between phases so that I can understand where in the workflow the system currently is.

**Acceptance criteria:**
- Given an SDLC process is running
- When an agent completes and hands off to the next agent
- Then I see a log entry indicating the handoff
- And I can clearly identify the start of the next phase
- And I can determine the current active agent at any time

### US-004: Error debugging

**Description:**
As a developer, I want to see detailed error messages and stack traces in the logs so that I can debug issues when processes fail.

**Acceptance criteria:**
- Given an SDLC process encounters an error
- When I view the logs
- Then I see the complete error message
- And I see the full stack trace with file names and line numbers
- And I can identify which agent and which operation failed
- And I see context about what was happening before the error

### US-005: Historical log access

**Description:**
As a developer, I want to access logs for completed SDLC processes so that I can review what happened in past executions.

**Acceptance criteria:**
- Given an SDLC process completed 1 hour ago
- When I navigate to the process detail page
- Then I see the complete log from that execution
- And the log file contains actual content (not empty)
- And the log is readable and properly formatted

### US-006: No empty log files

**Description:**
As a system administrator, I want log files to contain actual log content so that I can troubleshoot issues and verify processes ran correctly.

**Acceptance criteria:**
- Given an SDLC process has started
- When I check the log file path stored in the database
- Then the file exists on the filesystem
- And the file size is greater than 0 bytes
- And the file contains readable log content from the process

### US-007: Daemon mode stdout logging

**Description:**
As a system architect, I want `run_sdlc.py` to write logs to stdout when running in daemon mode so that the web server can capture the output.

**Acceptance criteria:**
- Given `run_sdlc.py` is invoked with the `--daemon` flag
- When the orchestrator initializes logging
- Then logs are written to stdout instead of separate files
- And all agent output goes to stdout
- And log format includes timestamps and agent identifiers
- And multi-line output (PRDs, code) is properly formatted

### US-008: Non-daemon mode file logging

**Description:**
As a command-line user, I want `run_sdlc.py` to continue using file-based logging when not in daemon mode so that my existing workflows are not disrupted.

**Acceptance criteria:**
- Given `run_sdlc.py` is invoked without the `--daemon` flag
- When the orchestrator initializes logging
- Then logs are written to file-based handlers
- And separate log files are created per agent
- And behavior is identical to current implementation
- And no stdout output interferes with script output

### US-009: Log viewer auto-refresh

**Description:**
As a developer, I want the log viewer to automatically refresh so that I see the latest output without manual intervention.

**Acceptance criteria:**
- Given I am viewing logs for a running SDLC process
- When new log content is written
- Then the log viewer automatically polls for updates
- And new content appears within 5 seconds
- And the viewer auto-scrolls to show latest content
- And I can manually pause auto-scroll to read specific sections

### US-010: Large log file handling

**Description:**
As a developer, I want to view logs efficiently even when they grow large so that the UI remains responsive throughout long SDLC processes.

**Acceptance criteria:**
- Given a log file has grown to 100KB or larger
- When I view the logs in the UI
- Then the viewer loads within 3 seconds
- And scrolling remains smooth
- And I can navigate to any part of the log
- And the server does not load the entire file into memory at once

### US-011: Error state visibility

**Description:**
As a developer, I want errors to be clearly visible in the log viewer so that I can quickly identify when something goes wrong.

**Acceptance criteria:**
- Given an SDLC process encounters an error
- When I view the logs
- Then error lines are visually distinct (color, highlighting, or prefix)
- And I can scroll directly to the first error
- And critical errors are distinguishable from warnings
- And the process status reflects the error state

### US-012: Timestamp visibility

**Description:**
As a developer, I want timestamps on log entries so that I can understand timing and sequence of events during SDLC execution.

**Acceptance criteria:**
- Given I am viewing logs for an SDLC process
- When I look at any log entry
- Then I see a timestamp indicating when it was logged
- And timestamps are in a readable format (ISO 8601 or similar)
- And I can determine how long each phase took
- And I can correlate log entries with wall-clock time

### US-013: Log file path correctness

**Description:**
As a system administrator, I want the database to store the correct log file path so that log retrieval works reliably.

**Acceptance criteria:**
- Given an SDLC process is started via the web UI
- When the process manager creates the subprocess
- Then the log file path stored in the database is correct
- And the path points to a file that will contain actual log content
- And the web server can read from that path
- And the file path is absolute and not relative

### US-014: Agent output formatting

**Description:**
As a developer, I want agent output to be properly formatted in logs so that PRDs, code snippets, and structured output are readable.

**Acceptance criteria:**
- Given Tanya produces a multi-line PRD
- When I view the logs
- Then the PRD formatting is preserved (headings, bullets, etc.)
- And code snippets maintain indentation
- And line breaks are rendered correctly
- And I can copy/paste formatted content from logs

### US-015: Concurrent process log isolation

**Description:**
As a developer, I want logs for different SDLC processes to be isolated so that I can run multiple processes without log interference.

**Acceptance criteria:**
- Given I start two SDLC processes simultaneously
- When I view logs for process A
- Then I see only logs for process A
- And logs for process B do not appear in process A's viewer
- And each process has its own log file
- And log files are named to prevent collisions

### US-016: Log viewer manual refresh

**Description:**
As a developer, I want to manually refresh the log viewer so that I can force an update if auto-refresh seems slow.

**Acceptance criteria:**
- Given I am viewing logs for an SDLC process
- When I click a refresh button
- Then the log viewer immediately fetches the latest content
- And I see any new log lines that were added
- And the refresh completes within 2 seconds
- And auto-refresh continues after manual refresh

### US-017: Log search capability

**Description:**
As a developer, I want to search within logs so that I can quickly find specific agent output or error messages.

**Acceptance criteria:**
- Given I am viewing logs with 500+ lines
- When I enter a search term
- Then matching log lines are highlighted
- And I can navigate between matches
- And the count of matches is displayed
- And search is case-insensitive by default

### US-018: Log download capability

**Description:**
As a developer, I want to download logs as a text file so that I can analyze them offline or share them with others.

**Acceptance criteria:**
- Given I am viewing logs for an SDLC process
- When I click a download button
- Then a text file downloads to my computer
- And the file contains the complete log content
- And the filename indicates the process name and timestamp
- And the format is plain text readable in any editor

### US-019: Process status correlation

**Description:**
As a developer, I want process status to accurately reflect log content so that I know when to expect logs and when a process has completed.

**Acceptance criteria:**
- Given I start an SDLC process
- When the status is "Running"
- Then logs are actively being written
- When the status is "Completed"
- Then logs are complete and no longer updating
- When the status is "Failed"
- Then logs contain error information explaining the failure

### US-020: Log retention verification

**Description:**
As an engineering manager, I want to verify that logs persist after process completion so that I can audit and review SDLC executions over time.

**Acceptance criteria:**
- Given an SDLC process completed 24 hours ago
- When I navigate to the process detail page
- Then I can still access the complete logs
- And the log file still exists on the filesystem
- And the content is unchanged from when the process completed
- And the database record still points to the correct log file
