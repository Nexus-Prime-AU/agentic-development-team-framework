# Web UI Metrics Not Working and SDLC Process Crashes

**Document Version:** 1.0
**Status:** Open
**Priority:** P0 (Critical)
**Issue Number:** #4

## Product overview

This document addresses critical failures in the Autonomous SDLC Agent Framework's web UI and process execution. The web UI displays all metrics as zero despite active agent execution, and the SDLC process crashes with EPIPE errors when attempting to communicate with the Claude Code MCP server. While Issue #3's logging fix successfully creates log files with content, the underlying architecture has a fundamental flaw: the SDLC process attempts to spawn Claude Code agents recursively from within a daemon subprocess, causing MCP server connectivity loss and process crashes.

This PRD proposes architectural solutions to make the framework functional, fix the broken metrics display, and ensure target projects receive their expected output artifacts.

## Goals

### Business goals

- Deliver a functional web UI that accurately displays SDLC execution status
- Enable users to monitor agent activity, execution time, and progress in real-time
- Prevent process crashes that block SDLC workflow completion
- Build a stable foundation for autonomous software development lifecycle execution

### User goals

- View accurate real-time metrics (execution time, turns used, active agents)
- See logs and artifacts created in target project directories
- Monitor SDLC progress without process failures
- Trust that the framework completes end-to-end workflows without crashing

### Non-goals

- Building a full-featured IDE integration at this stage
- Implementing historical analytics or trend analysis
- Creating multi-user collaboration features
- Adding authentication or user management (single-user tool for now)

## User personas

### Primary user: AI-assisted developer

A software engineer using the framework to automate development tasks from requirements to verified code. They need visibility into what the autonomous agents are doing and confidence that the process will complete successfully.

**Key characteristics:**
- Comfortable with command-line tools and web UIs
- Needs to debug when things go wrong
- Values transparency in automated processes
- Expects professional-grade tool reliability

### Role-based access

Single-user tool running locally. No authentication or role separation required in current version.

## Functional requirements

### Critical (P0) - Must fix for basic functionality

**FR-1: Resolve SDLC process EPIPE crashes**
The SDLC process must run to completion without crashing when attempting agent communication. This requires architectural changes to eliminate recursive MCP server calls.

**FR-2: Display accurate real-time metrics**
The web UI must show current values for:
- Total execution time (updating in real-time)
- Turns used vs. maximum turns allowed
- Count of currently active agents
- Current SDLC phase/status

**FR-3: Create target project artifacts**
The SDLC process must successfully create:
- `logs/` directory in target project with agent execution logs
- `issues/` directory in target project with task breakdowns
- Other artifacts as defined in the SDLC workflow

### High (P1) - Important for usability

**FR-4: Graceful error handling**
When errors occur, the system must:
- Display clear error messages in the UI
- Preserve log data for debugging
- Not leave orphaned processes
- Allow retry or cancellation

**FR-5: Process lifecycle management**
The web server must:
- Track active SDLC processes
- Handle process termination cleanly
- Update UI when processes complete or fail
- Clean up resources on shutdown

### Medium (P2) - Enhancements

**FR-6: Progress indicators**
Show which SDLC phase is currently executing (requirements analysis, planning, development, code review, testing, validation).

**FR-7: Log streaming**
Display real-time log output in the UI as agents work.

## User experience

### Entry points

**Web UI dashboard**
Users access the framework through a web interface at `http://localhost:3000`. From there they can:
- View active projects
- See real-time execution metrics
- Access logs and artifacts
- Monitor SDLC progress

### Core experience

**Starting an SDLC workflow**
1. User places a requirements file in `/requirements/{ISSUE_NUMBER}.txt`
2. Framework detects the file and starts SDLC process
3. Web UI immediately shows the new project with initial metrics
4. Metrics update in real-time as agents work
5. User can view logs streaming in real-time
6. Process completes successfully, final metrics displayed

**Monitoring execution**
- Dashboard shows all active projects
- Each project card displays: total time, turns used, active agents count
- Clicking a project shows detailed logs and agent activity
- Metrics refresh every 1-2 seconds without manual refresh

### Advanced features

**Manual intervention**
- Ability to pause/resume SDLC execution
- Option to cancel a running process
- Manual trigger for specific SDLC phases

### UI/UX highlights

- Clean, minimal interface showing critical information at a glance
- Color-coded status indicators (green=running, red=error, blue=complete)
- Real-time updates without page refreshes
- Mobile-responsive design for monitoring on any device

## Narrative

As a developer, I drop a requirements file into the framework's requirements folder and open the web UI. Immediately I see my project appear with "Tony" starting requirements analysis. The timer counts up from 0ms, showing me the process is alive. "Turns Used: 1/50" increments as Tony works. Within minutes, I see "Active Agents: 2" as Cowboy joins to create sub-tasks. The logs directory in my target project fills with detailed execution logs. Twenty minutes later, the metrics show "Completed in 1,247,503ms, 23/50 turns used" and my target project has working, tested code with full documentation. The framework just worked—no crashes, no mysteries, no manual intervention needed.

## Success metrics

### User-centric metrics

- **Time to first feedback:** < 5 seconds from requirements file drop to UI showing project
- **Metrics accuracy:** 100% accuracy in displayed vs. actual execution data
- **Process completion rate:** > 95% of SDLC workflows complete without crashes
- **User confidence:** Users can walk away and trust the process will complete

### Business metrics

- **Crash rate:** < 1% of SDLC executions crash with EPIPE or similar errors
- **Artifact delivery:** 100% of successful runs create expected logs/issues in target project
- **Real-time update latency:** Metrics update within 2 seconds of actual state change

### Technical metrics

- **Server uptime:** Web server runs for days without restart needed
- **Memory stability:** No memory leaks during long-running SDLC processes
- **Log file growth:** Target project logs capture all agent activities

## Technical considerations

### Integration points

**Current architecture (problematic):**
- Web server (Express.js) runs on port 3000
- `run_sdlc.py` spawned as subprocess using Anthropic Agent SDK
- Agent SDK tries to connect to Claude Code MCP server
- EPIPE error when subprocess loses MCP server connection

**Proposed architecture (Option 1 - Recommended):**
- Web server orchestrates SDLC directly via API calls
- No subprocess spawning of agent SDK
- Each "agent" is a specialized API endpoint or service
- MCP server connection maintained by web server, not subprocesses

**Alternative architecture (Option 2):**
- Keep agent SDK but run in-process with web server
- Share MCP server connection pool
- Synchronous execution model

### Data storage and privacy

**Current state:**
- Logs stored in framework root: `/Users/shanespeering/Dev/dev team 1a/logs/`
- Target project logs should be in: `{TARGET_PROJECT}/logs/`
- Issues should be in: `{TARGET_PROJECT}/issues/`

**Required changes:**
- Dual logging: framework logs for debugging, target project logs for deliverables
- Metrics stored in-memory or lightweight database (SQLite)
- No sensitive data in logs (sanitize API keys, tokens)

### Scalability and performance

**Current bottlenecks:**
- Single-threaded subprocess execution
- No connection pooling for MCP server
- Metrics not tracked, preventing UI updates

**Performance targets:**
- Support 3-5 concurrent SDLC workflows
- Metrics updates every 1-2 seconds
- Log file writes don't block UI updates

### Potential challenges

**Challenge 1: MCP server connection management**
The Claude Code MCP server isn't designed for subprocess spawning. We need to either:
- Keep connection in main process and orchestrate from there
- Build a lightweight agent simulation that doesn't need MCP
- Use HTTP API instead of MCP server (if available)

**Challenge 2: Agent context preservation**
If we move away from Agent SDK, we need to replicate:
- Context management per agent
- Message passing between agents
- State persistence across SDLC phases

**Challenge 3: Backward compatibility**
Existing agent definitions in `~/.claude/agents/` may need updates if we change architecture significantly.

**Challenge 4: Real-time metrics collection**
Need to instrument the SDLC process to emit:
- Timing events (start, phase changes, completion)
- Turn counters (each agent interaction)
- Active agent tracking (who's currently working)

## Milestones and sequencing

### Project estimate

**Total effort:** 16-20 hours (Claude time)
**Team size:** 3-4 agents (Cowboy, Developer, Colin, Terry)
**Timeline:** 2-3 development sessions

### Phase 1: Architecture decision and foundation (4-6 hours)

**Milestone:** Decide on architecture approach and implement core changes

**Tasks:**
- Research Anthropic Agent SDK constraints with MCP server
- Choose between Option 1 (refactor), Option 2 (in-process), or hybrid
- Implement metrics tracking infrastructure
- Add `/api/projects/<id>/metrics` endpoint
- Update backend to emit timing/turn/agent events

**Acceptance criteria:**
- Architecture decision documented with rationale
- Metrics endpoint returns real data (even if SDLC not fully working)
- No EPIPE crashes when starting SDLC process

### Phase 2: SDLC process stabilization (6-8 hours)

**Milestone:** SDLC runs end-to-end without crashes

**Tasks:**
- Refactor agent orchestration based on chosen architecture
- Implement dual logging (framework + target project)
- Create `logs/` and `issues/` directories in target project
- Fix MCP server connection handling
- Add process lifecycle management

**Acceptance criteria:**
- SDLC completes full workflow without EPIPE or other crashes
- Target project receives logs in `{PROJECT}/logs/`
- Target project receives issues in `{PROJECT}/issues/`
- Framework logs still captured for debugging

### Phase 3: UI integration and polish (4-6 hours)

**Milestone:** Web UI displays accurate real-time metrics

**Tasks:**
- Wire UI to new metrics endpoint
- Implement polling or WebSocket updates
- Add error state handling in UI
- Test with multiple concurrent projects
- Add graceful shutdown handling

**Acceptance criteria:**
- Total time counts up in real-time
- Turns used increments accurately
- Active agents count reflects reality
- UI updates within 2 seconds of backend state change
- Errors display clearly in UI

### Phase 4: Testing and validation (2-3 hours)

**Milestone:** Tony approves for production use

**Tasks:**
- End-to-end testing with real requirements
- Stress testing with 3-5 concurrent projects
- Error scenario testing (kill processes, network issues, etc.)
- Screenshot evidence of working metrics

**Acceptance criteria:**
- Screenshots show non-zero metrics during execution
- Target project logs/issues created successfully
- No crashes in 10 consecutive SDLC runs
- Tony QA sign-off

## User stories

### Authentication and access (if applicable)

**US-001: N/A - Single-user tool**
This is a local development tool with no authentication required in the current version.

### Core functionality

**US-002: View real-time execution metrics**
**As a** developer using the framework
**I want to** see accurate real-time metrics (time, turns, active agents)
**So that** I can monitor SDLC progress and know the system is working

**Acceptance criteria:**
- Total execution time displays and increments in milliseconds
- Turns used shows current count vs. maximum (e.g., "5/50")
- Active agents count shows how many agents are currently executing
- Metrics update within 2 seconds of actual state changes
- Metrics reset to zero when new project starts
- Completed projects show final metrics, not zero

**US-003: Execute SDLC without crashes**
**As a** developer
**I want to** run the SDLC process from requirements to working code
**So that** I can complete development workflows autonomously without errors

**Acceptance criteria:**
- SDLC process starts when requirements file is placed
- Process runs through all phases (requirements, planning, dev, review, test, QA)
- No EPIPE errors occur during execution
- No MCP server connection errors
- Process completes or fails gracefully with clear error message
- No orphaned processes left running after completion/failure

**US-004: Receive logs in target project**
**As a** developer
**I want to** see detailed logs created in my target project's logs directory
**So that** I can debug issues and understand what the agents did

**Acceptance criteria:**
- `{TARGET_PROJECT}/logs/` directory is created if it doesn't exist
- Agent execution logs are written to target project logs
- Logs include timestamps, agent names, and actions taken
- Logs are created even if SDLC fails partway through
- Framework logs still exist in framework root for system debugging

**US-005: Receive issues breakdown in target project**
**As a** developer
**I want to** see the issues and tasks created in my target project's issues directory
**So that** I can track what work was planned and completed

**Acceptance criteria:**
- `{TARGET_PROJECT}/issues/` directory is created if it doesn't exist
- PRD and sub-issues are written to target project issues folder
- Issue files follow naming convention: `issue-{NUM}-{TITLE}/`
- Issues include all user stories and acceptance criteria
- Issues are created during planning phase before development starts

**US-006: Monitor multiple projects simultaneously**
**As a** developer
**I want to** run multiple SDLC workflows concurrently
**So that** I can maximize throughput and work on multiple features in parallel

**Acceptance criteria:**
- Web UI shows all active projects in list/grid view
- Each project displays its own independent metrics
- Projects don't interfere with each other's execution
- Logs and artifacts go to correct target project directories
- System handles at least 3 concurrent projects without performance degradation

**US-007: See clear error messages on failure**
**As a** developer
**I want to** receive clear error messages when SDLC fails
**So that** I can understand what went wrong and how to fix it

**Acceptance criteria:**
- UI displays error state when process crashes
- Error message includes root cause (e.g., "EPIPE: Lost MCP server connection")
- Stack traces are logged but not shown in UI (available in logs)
- Error state shows which phase failed (e.g., "Failed during Development")
- User can dismiss error or retry from UI

### Process management

**US-008: Start SDLC from requirements file**
**As a** developer
**I want to** trigger SDLC by placing a requirements file
**So that** the framework automatically begins processing

**Acceptance criteria:**
- Requirements file placed in `/requirements/{ISSUE_NUM}.txt` triggers SDLC
- Framework detects file within 5 seconds
- New project appears in UI immediately upon detection
- Project status shows "Starting" or "Initializing"
- Requirements file content is parsed and used by Tanya agent

**US-009: Cancel running SDLC process**
**As a** developer
**I want to** cancel a running SDLC workflow
**So that** I can stop execution if I made a mistake or need to make changes

**Acceptance criteria:**
- UI provides "Cancel" button for running projects
- Clicking cancel terminates the SDLC process gracefully
- Active agents are stopped within 10 seconds
- Partial artifacts (logs, issues) are preserved
- Project status changes to "Cancelled"
- Resources are cleaned up (no zombie processes)

**US-010: View project execution history**
**As a** developer
**I want to** see completed and failed project executions
**So that** I can review past runs and learn from failures

**Acceptance criteria:**
- Completed projects remain visible in UI (don't disappear)
- Failed projects show error state and reason
- Each project shows: start time, end time, final status
- Clicking completed project shows full logs and artifacts
- History persists across web server restarts (stored in file or DB)

### Advanced features

**US-011: View real-time log streaming**
**As a** developer
**I want to** see logs stream in real-time in the UI
**So that** I can watch what agents are doing without opening log files

**Acceptance criteria:**
- Clicking a project opens detailed view with log stream
- Logs append in real-time as agents work (< 2 second delay)
- Logs are syntax-highlighted or formatted for readability
- Auto-scroll follows latest log entry
- User can pause auto-scroll to read earlier entries

**US-012: Filter projects by status**
**As a** developer
**I want to** filter projects by status (running, completed, failed)
**So that** I can focus on active work or debug failures

**Acceptance criteria:**
- Filter dropdown/buttons for: All, Running, Completed, Failed
- Selecting filter updates project list immediately
- Running count badge shows number of active projects
- Default view shows "Running" projects first
- Filter selection persists during session

**US-013: View agent activity timeline**
**As a** developer
**I want to** see a timeline of which agents worked when
**So that** I can understand the SDLC flow and identify bottlenecks

**Acceptance criteria:**
- Detailed project view shows timeline visualization
- Timeline indicates: agent name, start time, duration, status
- Concurrent agent activities shown in parallel
- Clicking timeline entry shows relevant logs
- Timeline updates in real-time during execution

### Error recovery

**US-014: Retry failed SDLC process**
**As a** developer
**I want to** retry a failed SDLC workflow
**So that** I can recover from transient errors without manual intervention

**Acceptance criteria:**
- Failed projects show "Retry" button in UI
- Clicking retry starts new SDLC run with same requirements
- Previous failure logs are preserved with timestamp
- New run gets new project instance (doesn't overwrite failure)
- Retry inherits corrected configuration if failure was due to config issue

**US-015: Resume interrupted SDLC process**
**As a** developer
**I want to** resume SDLC from the last successful phase
**So that** I don't have to restart from scratch after crashes

**Acceptance criteria:**
- SDLC process saves checkpoint after each phase completes
- Crash/interruption allows resume from last checkpoint
- Resume button appears for interrupted projects
- Resuming skips completed phases, continues from interruption point
- Logs indicate resume point and reason for interruption

### System health

**US-016: Monitor framework health**
**As a** developer
**I want to** see overall system health indicators
**So that** I can identify resource constraints or configuration issues

**Acceptance criteria:**
- Dashboard shows: CPU usage, memory usage, active processes
- Warning indicators when resources exceed thresholds (e.g., >80% memory)
- MCP server connection status (connected/disconnected)
- Number of available turns/tokens remaining
- Framework version and last update time

**US-017: Configure SDLC parameters**
**As a** developer
**I want to** configure max turns, timeouts, and agent settings
**So that** I can optimize the framework for my use cases

**Acceptance criteria:**
- Settings page accessible from dashboard
- Configurable parameters: max_turns, phase_timeout, agent_model, log_level
- Changes apply to new SDLC runs (not retroactive)
- Configuration persists across restarts (saved to file)
- Invalid configurations show validation errors before saving

### Integration

**US-018: Export project artifacts**
**As a** developer
**I want to** export all artifacts (logs, issues, code) for a project
**So that** I can share results or archive completed work

**Acceptance criteria:**
- Export button downloads ZIP of project artifacts
- ZIP contains: logs/, issues/, generated code, requirements file, summary
- Filename includes project name and timestamp
- Export works for completed, failed, and cancelled projects
- Large exports stream download (don't load entire ZIP in memory)

**US-019: Integrate with external issue trackers**
**As a** developer
**I want to** sync SDLC issues to GitHub/Jira
**So that** I can track work in my existing project management tools

**Acceptance criteria:**
- Configuration option to enable GitHub/Jira integration
- Issues created in target project are pushed to external tracker
- Issue status updates sync bidirectionally
- Comments on external issues appear in framework logs
- Integration failures don't block SDLC execution (log warning only)

### Testing and validation

**US-020: Run automated tests on generated code**
**As a** developer
**I want to** see automated test results for generated code
**So that** I can verify the SDLC produced working, tested code

**Acceptance criteria:**
- Terry agent creates test cases for generated code
- Tests execute automatically during Testing phase
- Test results (pass/fail counts) displayed in UI
- Screenshot evidence of tests passing attached to project
- Failed tests block QA phase, require Developer fixes

**US-021: Validate success criteria with screenshots**
**As a** developer
**I want to** see screenshot evidence of success criteria validation
**So that** I can trust the SDLC actually produced working features

**Acceptance criteria:**
- Tony QA agent captures screenshots during validation
- Screenshots uploaded and attached to project in UI
- UI shows gallery of screenshots with captions
- Engineering Manager reviews screenshots before declaring completion
- Missing screenshots prevent project completion

**US-022: Compare generated code to requirements**
**As a** developer
**I want to** see a diff/comparison of requirements vs. delivered features
**So that** I can verify all requirements were implemented

**Acceptance criteria:**
- Summary page shows requirements checklist with completion status
- Each requirement links to implementing code or issue
- Unimplemented requirements highlighted in red
- Acceptance criteria shown with pass/fail status
- Summary generated automatically by Engineering Manager during validation

