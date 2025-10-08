# Product Requirements Document: Web Server Interface for SDLC Framework

**Document version:** 1.0
**Product:** Autonomous SDLC Framework - Web Management Interface
**Issue:** #1
**Created:** 2025-10-08

## Product overview

### Product summary

This project adds a web-based management interface to the Autonomous SDLC Framework, transforming it from a command-line only tool into a multi-project orchestration system. The web interface will allow users to launch multiple SDLC processes simultaneously, monitor their progress in real-time, and manage running projects through an intuitive UI. Each project will run as a background process that continuously writes to a log file, with the web interface reading these logs to display real-time status, progress metrics, and execution timing data.

## Goals

### Business goals

- Enable the framework to manage multiple client projects simultaneously
- Provide visibility into framework execution and resource consumption
- Create a production-ready interface for non-technical users to interact with the SDLC framework
- Reduce cognitive overhead by moving from console-based to web-based management
- Establish foundation for future multi-tenant SaaS offering

### User goals

- Launch SDLC processes without needing command-line knowledge
- Monitor multiple running projects from a single dashboard
- Understand how long agents spend on specific tasks (measured in real Claude time)
- Optimize turn allocation by seeing actual usage vs. allocated turns
- Kill long-running or problematic processes with a single click
- Review project logs and status updates in real-time

### Non-goals

- This is NOT a code editor or IDE replacement
- This does NOT provide real-time agent chat or interaction mid-process
- This does NOT include user authentication or multi-user support in v1
- This does NOT include cloud deployment or hosted service features
- This does NOT modify the core SDLC agent logic or workflow

## User personas

### Key user types

1. **Framework Operator** - Primary persona: Developer or technical lead who runs the SDLC framework for multiple projects
2. **Project Manager** - Secondary persona: Non-technical stakeholder who needs visibility into progress
3. **Framework Developer** - Tertiary persona: Engineer working on the framework itself who needs debugging capabilities

### Basic persona details

**Framework Operator (Primary)**
- Manages 3-10 concurrent projects using the SDLC framework
- Needs to start projects quickly without remembering command syntax
- Wants to optimize turn allocation based on historical data
- Requires ability to stop projects that are taking too long or going off track
- Values visibility into what each agent is currently doing

**Project Manager (Secondary)**
- Non-technical stakeholder wanting project status
- Needs simple view of which projects are running vs. completed
- Wants to see time spent on tasks for planning purposes
- May need to view logs to understand what work was done

**Framework Developer (Tertiary)**
- Debugging the framework itself
- Needs detailed logs and timing information
- Wants to see exact agent behavior and decision flow
- Uses interface to test framework changes

### Role-based access

Version 1 has no authentication. All users have full access to:
- Start new projects
- View all running projects
- Kill any running project
- View all logs and timing data

Future versions may add role-based permissions for multi-tenant deployment.

## Functional requirements

### Priority 1 (Must Have - v1)

**FR-1.1: Project initialization workflow**
- User clicks "Start New Project" button
- File picker allows selection of project directory from filesystem
- System detects if directory is a Git repository automatically
- User specifies turn allocation (suggested: 200, 400, or custom)
- System validates directory contains requirements file(s)
- System launches SDLC process as background process with PID tracking

**FR-1.2: Process management**
- System launches each SDLC process using Python subprocess as daemon
- Each process writes to dedicated log file: `/logs/{project_name}_{timestamp}.log`
- System records process metadata in simple text-based database (JSON or line-delimited)
- Process metadata includes: PID, project_path, git_enabled, max_turns, start_time, status, log_path

**FR-1.3: Dashboard view**
- Table displays all tracked projects with columns:
  - Project name (derived from directory name)
  - Status (Running / Complete / Error)
  - Current phase (based on log parsing: Requirements / Planning / Development / Review / Testing / QA)
  - Turns used / Turns allocated
  - Elapsed time (real time in milliseconds/seconds/minutes/hours)
  - Actions (View Logs / Kill Process)
- Auto-refresh every 5 seconds (with manual refresh button)
- Color-coded status indicators (green=running, blue=complete, red=error)

**FR-1.4: Real-time log parsing**
- System reads log files to extract:
  - Current SDLC phase
  - Agent currently executing
  - Turn consumption count
  - Time spent per agent/phase
  - Completion status
  - Error messages if any
- Log parser handles partial logs (process still writing)
- Parser identifies completion markers in logs

**FR-1.5: Process termination**
- Kill button sends SIGTERM to process PID
- System updates process status to "Killed"
- Confirmation dialog before killing to prevent accidental termination

**FR-1.6: Timing and metrics tracking**
- Framework modified to emit structured timing logs for each agent action
- Log format includes: `[TIMING] agent=<name> task=<description> duration_ms=<milliseconds>`
- Web interface aggregates timing data from logs
- Display shows time breakdown by agent and by SDLC phase
- All timing uses real Claude time (actual milliseconds/seconds, not fictional estimates)

### Priority 2 (Should Have - v1.1)

**FR-2.1: Log viewer interface**
- Click "View Logs" opens modal with full log content
- Syntax highlighting for log levels (INFO, WARNING, ERROR)
- Auto-scroll to bottom option
- Search/filter functionality within logs

**FR-2.2: Historical project archive**
- Completed projects moved to "Completed" tab
- Retention of historical timing data for analysis
- Export timing reports as CSV or JSON

**FR-2.3: Turn optimization recommendations**
- System analyzes completed projects to suggest optimal turn allocation
- Shows "Last 5 runs used avg X turns, suggest allocating Y"
- Helps users avoid over-allocating or under-allocating

### Priority 3 (Nice to Have - v2)

**FR-3.1: Project templates**
- Save common configurations (Git vs non-Git, typical turn counts)
- Quick-launch from template

**FR-3.2: Notifications**
- Desktop notifications when project completes or errors
- Email notifications for long-running projects

**FR-3.3: Agent activity visualization**
- Real-time visualization of which agent is active
- Timeline view of agent handoffs

## User experience

### Entry points

1. **Primary entry**: User navigates to `http://localhost:5000` (or configured port)
2. **Direct launch**: User can still use CLI `python run_sdlc.py` which continues to work unchanged

### Core experience

**Starting a project:**
1. User sees dashboard (empty if no projects running)
2. Clicks "Start New Project" button
3. File picker dialog opens to select project directory
4. System auto-detects Git status, shows confirmation
5. User enters turn allocation (default 200 pre-filled)
6. Clicks "Start" button
7. Project appears in dashboard table with "Running" status
8. User sees real-time updates as project progresses

**Monitoring a project:**
1. Dashboard auto-refreshes every 5 seconds
2. User sees current phase, agent, and turn usage
3. User clicks "View Logs" to see detailed output
4. User sees timing breakdown showing agent time consumption

**Completing a project:**
1. Project status changes to "Complete" when SDLC finishes
2. Final timing report shows in dashboard
3. User can view full logs to see what was built
4. User can archive or keep in dashboard

### Advanced features

- Manual refresh button for immediate update
- Filter projects by status
- Sort by elapsed time, turns used, project name
- Kill multiple processes with batch actions

### UI/UX highlights

- Clean, minimal interface using TailwindCSS or similar
- Responsive design (works on laptop/desktop)
- Fast load times (under 2 seconds)
- No page reloads (SPA architecture preferred)
- Clear visual hierarchy (most important info = status and progress)
- Color coding for quick status scanning

## Narrative

As a framework operator, I open the web interface and immediately see which of my projects are currently running. I notice one project has been running for 45 minutes and has used 180 of its allocated 200 turns, so I click to view its logs and see it's in the QA phase and nearly complete. I decide to start another project, so I click "Start New Project," select my client's project directory from the file picker, confirm it's a Git repository, and allocate 400 turns since this is a complex issue. Within seconds, the new project appears in my dashboard with "Running" status. Throughout the day, I can glance at the dashboard to see progress on all my projects, and when one completes, I review the timing report to see that it only used 240 of the 400 turns I allocated, so next time I'll allocate 250 to save resources. If a project starts going off track based on what I see in the logs, I can click the Kill button to stop it immediately.

## Success metrics

### User-centric metrics

- Time to start new project: under 30 seconds from opening UI to process launched
- Dashboard information accuracy: 100% match between actual process state and displayed state
- User can determine project status within 5 seconds of viewing dashboard
- Zero data loss: all logs and timing data persisted even if web server restarts

### Business metrics

- Support for 10+ concurrent projects without performance degradation
- 90% reduction in time spent managing projects vs. CLI-only approach
- Turn allocation optimization: users allocate 20% fewer turns after using timing data

### Technical metrics

- Web interface responds to requests in under 200ms
- Log parsing handles files up to 100MB without performance issues
- Process management handles 20+ concurrent SDLC processes
- Zero zombie processes: all terminated processes cleaned up properly

## Technical considerations

### Integration points

**Framework modifications required:**
- Modify `run_sdlc.py` to accept `--daemon` flag for background execution
- Add structured logging output with `[TIMING]` tags for metrics
- Emit progress markers: `[PHASE] <phase_name>` and `[AGENT] <agent_name>`
- Emit completion markers: `[COMPLETE]` or `[ERROR]` for log parsing

**Web server stack:**
- Python-based web framework (Flask or FastAPI recommended)
- Serves both API endpoints and static HTML/JS/CSS
- No database required: use simple JSON file for process tracking
- WebSocket or SSE for real-time updates (optional, can use polling initially)

**File system structure:**
```
/web/
  /server/
    app.py              # Web server entry point
    process_manager.py  # Manages SDLC subprocess launching/killing
    log_parser.py       # Parses log files for status/metrics
    data_store.py       # Simple JSON-based persistence
  /static/
    /css/
    /js/
  /templates/
    index.html          # Main dashboard
/logs/                  # SDLC process logs
/data/
  processes.json        # Process tracking database
```

### Data storage and privacy

**Process database (processes.json):**
```json
{
  "projects": [
    {
      "id": "uuid",
      "name": "my-project",
      "path": "/Users/user/projects/my-project",
      "pid": 12345,
      "git_enabled": true,
      "max_turns": 200,
      "status": "running",
      "start_time": "2025-10-08T10:30:00Z",
      "log_path": "/logs/my-project_20251008_103000.log"
    }
  ]
}
```

**Privacy considerations:**
- No user authentication in v1 (single-user system)
- All data stored locally on server filesystem
- No external API calls or data transmission
- Logs may contain sensitive project code (ensure server is localhost-only)

### Scalability and performance

**Current scale targets:**
- 10-20 concurrent SDLC processes
- 100MB log files
- 1000 historical projects
- Single server deployment

**Performance optimizations:**
- Cache parsed log data (refresh every 5 seconds, not on every request)
- Use tail-based log reading (read last N lines, not entire file)
- Implement log rotation for completed projects
- Use efficient file watching (inotify on Linux, FSEvents on macOS)

**Known limitations:**
- Single server only (no horizontal scaling in v1)
- Process management tied to server lifecycle (server restart loses PID tracking)
- Log parsing is CPU-bound (may struggle with 50+ concurrent projects)

### Potential challenges

**Challenge 1: Process persistence across server restarts**
- Problem: If web server restarts, PID tracking is lost
- Solution: On startup, scan processes.json and verify PIDs still exist using `ps`
- Alternative: Store PID files like traditional daemons

**Challenge 2: Log parsing performance**
- Problem: Reading large log files on every refresh is slow
- Solution: Track last read position, only parse new lines
- Alternative: Have SDLC process write separate status.json file with current state

**Challenge 3: Cross-platform file path handling**
- Problem: File picker and path handling differs on macOS/Linux/Windows
- Solution: Use Python pathlib for all path operations
- Alternative: Initially support macOS/Linux only, add Windows later

**Challenge 4: Turn counting accuracy**
- Problem: Current framework may not emit turn count to logs
- Solution: Modify agent SDK wrapper to track and log turn consumption
- Validation: Compare logged turns to actual API usage

**Challenge 5: Zombie process cleanup**
- Problem: Killed processes may leave orphaned child processes
- Solution: Use process groups (setpgid) and kill entire group
- Validation: Test kill functionality thoroughly on all platforms

## Milestones and sequencing

### Project estimate

**Total effort:** 15-20 Claude hours (actual execution time)
**Team size:** 4-6 agents (Tanya, Cowboy, Developer, Colin, Terry, Tony)
**Target completion:** 5-7 calendar days with parallel agent work

### Suggested phases

**Phase 1: Foundation (5 Claude hours)**
- Sub-issue 1.1: Web server skeleton (Flask/FastAPI setup)
- Sub-issue 1.2: Process manager (launch/kill/track SDLC processes)
- Sub-issue 1.3: Simple JSON data store for process tracking
- Milestone: Can launch SDLC process via web API and track PID

**Phase 2: Core interface (4 Claude hours)**
- Sub-issue 2.1: Dashboard HTML/CSS with project table
- Sub-issue 2.2: Start new project dialog and file picker
- Sub-issue 2.3: Real-time status updates (polling-based)
- Milestone: Can start project via UI and see it in dashboard

**Phase 3: Log integration (3 Claude hours)**
- Sub-issue 3.1: Log parser with phase/agent/status extraction
- Sub-issue 3.2: Framework modifications for structured logging
- Sub-issue 3.3: Log viewer interface in web UI
- Milestone: Dashboard shows real-time SDLC phase and agent

**Phase 4: Timing and metrics (3 Claude hours)**
- Sub-issue 4.1: Framework timing instrumentation
- Sub-issue 4.2: Timing data aggregation and display
- Sub-issue 4.3: Turn usage tracking and display
- Milestone: Dashboard shows accurate timing and turn consumption

**Phase 5: Testing and polish (3-5 Claude hours)**
- Sub-issue 5.1: Integration tests for process lifecycle
- Sub-issue 5.2: UI testing with Puppeteer
- Sub-issue 5.3: Error handling and edge cases
- Sub-issue 5.4: Documentation and deployment guide
- Milestone: Production-ready web interface with full test coverage

## User stories

### Authentication and access (if applicable)

**US-001: Single-user local access**
- **ID:** US-001
- **Title:** Access web interface on localhost
- **Description:** As a framework operator, I want to access the web interface on localhost without authentication so that I can quickly manage projects on my local machine
- **Acceptance criteria:**
  - [ ] Web server starts on `http://localhost:5000` by default
  - [ ] Port can be configured via environment variable or config file
  - [ ] Browser can access interface without login or authentication
  - [ ] Server binds to localhost only (not accessible from network)
  - [ ] Clear error message if port is already in use

### Project initialization

**US-002: Start new project**
- **ID:** US-002
- **Title:** Launch SDLC process for new project
- **Description:** As a framework operator, I want to start a new SDLC project by selecting a directory and configuring turn allocation so that the framework begins autonomous development
- **Acceptance criteria:**
  - [ ] "Start New Project" button is prominently displayed on dashboard
  - [ ] Clicking button opens project configuration dialog
  - [ ] File picker allows browsing and selecting project directory
  - [ ] System validates selected directory exists and is accessible
  - [ ] System detects if directory is a Git repository and displays result
  - [ ] Turn allocation field accepts numeric input (default: 200)
  - [ ] System validates directory contains `/requirements/` folder with .txt files
  - [ ] Error message displayed if requirements folder is missing
  - [ ] "Start" button launches SDLC process as background daemon
  - [ ] New project appears in dashboard immediately with "Running" status
  - [ ] Dialog closes after successful launch

**US-003: Detect Git repository**
- **ID:** US-003
- **Title:** Automatically detect Git repository status
- **Description:** As a framework operator, I want the system to automatically detect if a project directory is a Git repository so that I don't need to manually specify this setting
- **Acceptance criteria:**
  - [ ] System checks for `.git` folder in selected directory
  - [ ] Git status displayed as "Git Repository: Yes" or "Git Repository: No"
  - [ ] User can override auto-detection if needed
  - [ ] Git detection completes in under 1 second
  - [ ] Works for both initialized repos and non-Git directories

**US-004: Configure turn allocation**
- **ID:** US-004
- **Title:** Set maximum turn allocation for SDLC process
- **Description:** As a framework operator, I want to specify how many turns to allocate so that I can balance resource usage and project complexity
- **Acceptance criteria:**
  - [ ] Turn allocation field accepts integers between 50 and 1000
  - [ ] Default value is 200
  - [ ] Quick-select buttons for common values: 200, 400
  - [ ] Input validation prevents non-numeric or out-of-range values
  - [ ] Helpful hint text explains what turns represent
  - [ ] Turn allocation saved to process metadata

**US-005: Validate project requirements**
- **ID:** US-005
- **Title:** Verify project has valid requirements files
- **Description:** As a framework operator, I want the system to validate that a project has requirements files before launching so that I don't waste turns on invalid projects
- **Acceptance criteria:**
  - [ ] System checks for `/requirements/` directory in project path
  - [ ] System verifies at least one `.txt` file exists in requirements directory
  - [ ] Error message displayed if requirements missing: "No requirements found. Please add requirements files to /requirements/ folder"
  - [ ] Validation happens before launching process
  - [ ] User can click to view list of found requirement files

### Dashboard and monitoring

**US-006: View running projects dashboard**
- **ID:** US-006
- **Title:** See all projects in single dashboard view
- **Description:** As a framework operator, I want to see all running and completed projects in a table view so that I can monitor multiple projects at once
- **Acceptance criteria:**
  - [ ] Dashboard displays table with columns: Project Name, Status, Phase, Turns, Time, Actions
  - [ ] Table shows all tracked projects (running, completed, errored)
  - [ ] Empty state message displayed when no projects exist: "No projects yet. Click Start New Project to begin."
  - [ ] Table updates automatically every 5 seconds
  - [ ] Projects sorted by start time (newest first) by default
  - [ ] Table is responsive and readable on laptop screens (1280px+)

**US-007: View project status**
- **ID:** US-007
- **Title:** See real-time status of each project
- **Description:** As a framework operator, I want to see the current status of each project so that I know if it's running, complete, or errored
- **Acceptance criteria:**
  - [ ] Status displayed as: "Running", "Complete", "Error", or "Killed"
  - [ ] Color-coded indicators: green for Running, blue for Complete, red for Error, gray for Killed
  - [ ] Status updates within 5 seconds of actual process state change
  - [ ] Status badge is visually distinct and easy to scan
  - [ ] Tooltip explains what each status means

**US-008: View current SDLC phase**
- **ID:** US-008
- **Title:** See which SDLC phase is currently executing
- **Description:** As a framework operator, I want to know which phase of the SDLC is currently running so that I can understand project progress
- **Acceptance criteria:**
  - [ ] Phase displayed as: "Requirements", "Planning", "Development", "Review", "Testing", "QA", or "Complete"
  - [ ] Phase extracted from log file parsing
  - [ ] Phase updates within 5 seconds of actual phase change
  - [ ] Phase shown as "-" if cannot be determined from logs
  - [ ] Current agent name shown in tooltip (e.g., "Development - Cowboy")

**US-009: View turn usage**
- **ID:** US-009
- **Title:** See turns used vs. turns allocated
- **Description:** As a framework operator, I want to see how many turns have been consumed so that I know if a project is on track or using more resources than expected
- **Acceptance criteria:**
  - [ ] Turn usage displayed as "X / Y" format (e.g., "120 / 200")
  - [ ] Turns used count extracted from log file
  - [ ] Progress bar visualizes turn consumption percentage
  - [ ] Warning indicator if turns used exceeds 90% of allocation
  - [ ] Turns update within 5 seconds of actual usage

**US-010: View elapsed time**
- **ID:** US-010
- **Title:** See real time elapsed since project start
- **Description:** As a framework operator, I want to see how long a project has been running in real clock time so that I can estimate when it might complete
- **Acceptance criteria:**
  - [ ] Elapsed time calculated from process start_time to current time
  - [ ] Time displayed in human-readable format: "Xh Ym Zs" or "Xm Ys" or "Xs"
  - [ ] Time updates every second (not just every 5 second refresh)
  - [ ] For completed projects, shows total duration
  - [ ] Milliseconds shown for sub-second durations

**US-011: Manual refresh dashboard**
- **ID:** US-011
- **Title:** Manually refresh dashboard data
- **Description:** As a framework operator, I want to manually refresh the dashboard so that I can see updates immediately without waiting for auto-refresh
- **Acceptance criteria:**
  - [ ] Refresh button displayed prominently near dashboard title
  - [ ] Clicking refresh button immediately fetches latest data
  - [ ] Loading indicator shown during refresh
  - [ ] Refresh completes in under 2 seconds
  - [ ] Auto-refresh timer resets after manual refresh

**US-012: Sort and filter projects**
- **ID:** US-012
- **Title:** Sort or filter project list
- **Description:** As a framework operator, I want to sort or filter projects so that I can find specific projects quickly when managing many concurrent jobs
- **Acceptance criteria:**
  - [ ] Filter dropdown allows filtering by status: All, Running, Complete, Error
  - [ ] Table column headers are clickable for sorting
  - [ ] Can sort by: Project Name (alphabetical), Status, Time (ascending/descending)
  - [ ] Sort direction indicator (up/down arrow) shown on active column
  - [ ] Filter and sort state preserved during auto-refresh
  - [ ] URL updates with filter/sort parameters for bookmarking

### Process management

**US-013: Kill running process**
- **ID:** US-013
- **Title:** Terminate a running SDLC process
- **Description:** As a framework operator, I want to kill a running process so that I can stop work that is taking too long or going in the wrong direction
- **Acceptance criteria:**
  - [ ] "Kill" button displayed in Actions column for running processes
  - [ ] Confirmation dialog appears: "Are you sure you want to kill this process? This cannot be undone."
  - [ ] Clicking "Confirm" sends SIGTERM to process PID
  - [ ] Process status updates to "Killed" within 5 seconds
  - [ ] Kill button disabled after process is killed
  - [ ] System handles case where PID no longer exists gracefully
  - [ ] Error message if kill operation fails: "Failed to kill process. It may have already exited."

**US-014: View process logs**
- **ID:** US-014
- **Title:** View detailed logs for a project
- **Description:** As a framework operator, I want to view the full log output for a project so that I can understand what the framework is doing and debug issues
- **Acceptance criteria:**
  - [ ] "View Logs" button in Actions column for all projects
  - [ ] Clicking button opens modal overlay with log viewer
  - [ ] Log viewer displays full log file content
  - [ ] Logs automatically scroll to bottom for running processes
  - [ ] User can scroll up to view historical logs
  - [ ] Auto-scroll can be toggled off
  - [ ] Syntax highlighting for log levels: INFO (blue), WARNING (yellow), ERROR (red)
  - [ ] Modal has "Close" button and closes on ESC key or background click
  - [ ] For running processes, logs update every 2 seconds

**US-015: Track process PID**
- **ID:** US-015
- **Title:** Reliably track process ID for each SDLC job
- **Description:** As a framework operator, I want the system to track process IDs so that processes can be killed reliably and orphan processes can be identified
- **Acceptance criteria:**
  - [ ] When process is launched, PID is captured and stored in processes.json
  - [ ] PID is verified to exist using system `ps` command
  - [ ] If PID no longer exists, status is updated to "Error" or "Complete" based on logs
  - [ ] PID tracking works on macOS and Linux
  - [ ] Process group ID (PGID) is also tracked for reliable killing
  - [ ] On web server restart, PIDs are validated and stale entries removed

**US-016: Clean up completed processes**
- **ID:** US-016
- **Title:** Archive completed project data
- **Description:** As a framework operator, I want completed projects to be cleanly archived so that the dashboard remains focused on active work
- **Acceptance criteria:**
  - [ ] Completed projects remain in dashboard until manually archived
  - [ ] "Archive" button shown for completed/errored/killed projects
  - [ ] Archived projects moved to "Completed" tab
  - [ ] Logs retained for archived projects
  - [ ] Archived projects can be restored to main view
  - [ ] Can bulk archive all completed projects

### Timing and metrics

**US-017: View agent timing breakdown**
- **ID:** US-017
- **Title:** See time spent by each agent
- **Description:** As a framework operator, I want to see how much time each agent spent on their work so that I can understand where time is being consumed
- **Acceptance criteria:**
  - [ ] Clicking project name expands row to show timing details
  - [ ] Timing table shows: Agent Name, Time Spent (in ms/s/m), Percentage of Total
  - [ ] Timing data extracted from `[TIMING]` log entries
  - [ ] Times use real Claude execution time (milliseconds/seconds)
  - [ ] Total time matches elapsed time
  - [ ] Timing updates in real-time for running processes

**US-018: View phase timing breakdown**
- **ID:** US-018
- **Title:** See time spent in each SDLC phase
- **Description:** As a framework operator, I want to see how long each SDLC phase took so that I can identify bottlenecks
- **Acceptance criteria:**
  - [ ] Expanded project view shows phase timing table
  - [ ] Phase table shows: Phase Name, Time Spent, Agent Count
  - [ ] Phases shown: Requirements, Planning, Development, Review, Testing, QA
  - [ ] Phase timing extracted from `[PHASE]` log markers
  - [ ] For running processes, current phase shows elapsed time
  - [ ] Completed phases show final duration

**US-019: Track turn usage accuracy**
- **ID:** US-019
- **Title:** Compare allocated turns to actual usage
- **Description:** As a framework operator, I want to see if I'm over-allocating or under-allocating turns so that I can optimize future allocations
- **Acceptance criteria:**
  - [ ] Completed projects show "Allocated: X, Used: Y, Efficiency: Z%"
  - [ ] Efficiency calculated as (Used / Allocated) * 100
  - [ ] Warning shown if efficiency < 50% (over-allocated) or > 95% (under-allocated)
  - [ ] Historical average efficiency shown across all completed projects
  - [ ] Suggestion displayed: "Based on history, allocate X turns next time"

**US-020: Export timing report**
- **ID:** US-020
- **Title:** Download timing data for analysis
- **Description:** As a framework operator, I want to export timing data so that I can analyze it in spreadsheets or other tools
- **Acceptance criteria:**
  - [ ] "Export" button in Actions column for completed projects
  - [ ] Export generates JSON file with full timing breakdown
  - [ ] JSON includes: project_name, total_time, agent_times[], phase_times[], turn_usage
  - [ ] File downloads with name: `{project_name}_timing_{timestamp}.json`
  - [ ] Export includes metadata: framework_version, start_time, end_time
  - [ ] Can export multiple projects at once (bulk export)

### Logging and instrumentation

**US-021: Parse structured logs**
- **ID:** US-021
- **Title:** Extract status and metrics from log files
- **Description:** As a system, I need to parse SDLC log files to extract phase, agent, status, and timing information so that the web interface can display real-time progress
- **Acceptance criteria:**
  - [ ] Log parser reads log files from disk
  - [ ] Parser extracts `[PHASE]` markers to determine current phase
  - [ ] Parser extracts `[AGENT]` markers to determine current agent
  - [ ] Parser extracts `[TIMING]` entries for time tracking
  - [ ] Parser extracts `[COMPLETE]` or `[ERROR]` markers for final status
  - [ ] Parser handles incomplete log files (process still writing)
  - [ ] Parser uses efficient tail reading (last N lines, not full file)
  - [ ] Parser caches results and only re-parses new lines
  - [ ] Parsing completes in under 100ms for 100MB log file

**US-022: Emit structured timing logs**
- **ID:** US-022
- **Title:** Framework emits timing data to logs
- **Description:** As a system, the SDLC framework needs to emit structured timing data so that the web interface can track how long agents work on tasks
- **Acceptance criteria:**
  - [ ] Framework modified to track start/end time for each agent invocation
  - [ ] Timing log format: `[TIMING] agent=<name> task=<description> duration_ms=<milliseconds>`
  - [ ] Timing logs emitted after each agent completes
  - [ ] Timing uses real Claude execution time (actual clock time)
  - [ ] Turn count logged: `[TURNS] used=<count> allocated=<total>`
  - [ ] Phase transitions logged: `[PHASE] entering=<phase_name>`
  - [ ] Agent transitions logged: `[AGENT] starting=<agent_name>`

**US-023: Handle log rotation**
- **ID:** US-023
- **Title:** Manage large log files
- **Description:** As a system, I need to handle very large log files so that the web interface remains performant even for long-running projects
- **Acceptance criteria:**
  - [ ] Log files larger than 50MB are automatically rotated
  - [ ] Rotated logs named: `{project}_{timestamp}.log.1`, `.log.2`, etc.
  - [ ] Log parser reads all rotated logs for complete project history
  - [ ] Active log file is always the main `.log` file
  - [ ] Rotation happens without interrupting running process
  - [ ] Rotated logs compressed with gzip to save disk space

**US-024: Error detection from logs**
- **ID:** US-024
- **Title:** Automatically detect errors in logs
- **Description:** As a framework operator, I want the system to automatically detect when a process has errored so that I can investigate failures quickly
- **Acceptance criteria:**
  - [ ] Log parser scans for `[ERROR]` markers
  - [ ] Project status changes to "Error" if error markers found
  - [ ] Last error message extracted and displayed in dashboard tooltip
  - [ ] Error detection happens within 5 seconds of error being logged
  - [ ] Multiple errors tracked (can view all errors, not just last one)
  - [ ] System distinguishes recoverable errors from fatal errors

### Background process management

**US-025: Launch process as daemon**
- **ID:** US-025
- **Title:** Run SDLC process in background
- **Description:** As a system, I need to launch SDLC processes as background daemons so that they continue running independently of the web server
- **Acceptance criteria:**
  - [ ] SDLC process launched using Python subprocess with Popen
  - [ ] Process launched with `--daemon` flag to run in background
  - [ ] Process output redirected to dedicated log file
  - [ ] Process PID captured and stored
  - [ ] Process uses process group for reliable killing
  - [ ] Process continues running if web server restarts
  - [ ] Process properly daemonized (detached from terminal)

**US-026: Persist process metadata**
- **ID:** US-026
- **Title:** Store running process information
- **Description:** As a system, I need to persist process metadata to disk so that the web interface can track processes across server restarts
- **Acceptance criteria:**
  - [ ] Process metadata stored in `/data/processes.json`
  - [ ] JSON contains: id, name, path, pid, git_enabled, max_turns, status, start_time, log_path
  - [ ] File updated atomically (write to temp file, then rename)
  - [ ] File locked during updates to prevent corruption
  - [ ] On web server startup, processes.json is loaded
  - [ ] Stale PIDs (no longer exist) are cleaned up on startup

**US-027: Validate process state on startup**
- **ID:** US-027
- **Title:** Verify tracked processes on web server restart
- **Description:** As a system, I need to validate that tracked processes still exist when the web server restarts so that the dashboard shows accurate information
- **Acceptance criteria:**
  - [ ] On startup, system reads processes.json
  - [ ] For each process with status "Running", system checks if PID exists
  - [ ] PID validation uses `ps -p <pid>` command
  - [ ] If PID doesn't exist, system checks log file for completion/error status
  - [ ] Status updated to "Complete" or "Error" based on log analysis
  - [ ] If log is incomplete, status set to "Error" (process died unexpectedly)
  - [ ] Dashboard shows correct state within 10 seconds of server startup

### Edge cases and error handling

**US-028: Handle missing log file**
- **ID:** US-028
- **Title:** Gracefully handle missing or inaccessible logs
- **Description:** As a system, I need to handle cases where log files are missing or unreadable so that the web interface doesn't crash
- **Acceptance criteria:**
  - [ ] If log file doesn't exist, status shown as "Unknown"
  - [ ] Error message logged to server logs
  - [ ] Dashboard shows helpful message: "Log file not found. Process may have failed to start."
  - [ ] Retry reading log file on next refresh
  - [ ] If log file becomes available, parsing resumes normally

**US-029: Handle disk space issues**
- **ID:** US-029
- **Title:** Detect and warn about low disk space
- **Description:** As a framework operator, I want to be warned if disk space is low so that I can prevent log files from causing system issues
- **Acceptance criteria:**
  - [ ] System checks available disk space before launching new process
  - [ ] Warning displayed if less than 1GB free space
  - [ ] Prevent launching new processes if less than 500MB free
  - [ ] Warning banner on dashboard if disk space critical
  - [ ] Log rotation triggered more aggressively when space is low

**US-030: Handle zombie processes**
- **ID:** US-030
- **Title:** Prevent and clean up zombie processes
- **Description:** As a system, I need to prevent zombie processes so that system resources aren't leaked
- **Acceptance criteria:**
  - [ ] When killing process, entire process group is killed (not just parent)
  - [ ] System periodically checks for orphaned processes
  - [ ] Zombie processes are reaped using `wait()` calls
  - [ ] Process cleanup happens on web server shutdown
  - [ ] Monitoring endpoint shows count of zombie processes (should be 0)

**US-031: Handle concurrent access**
- **ID:** US-031
- **Title:** Support multiple browser windows safely
- **Description:** As a framework operator, I want to open multiple browser windows showing the dashboard so that I can monitor projects from different screens
- **Acceptance criteria:**
  - [ ] Multiple browser windows can access interface simultaneously
  - [ ] File locking prevents corruption of processes.json
  - [ ] All windows show consistent data after refresh
  - [ ] Launching project from one window appears in all windows
  - [ ] Killing process from one window updates all windows

**US-032: Handle file picker errors**
- **ID:** US-032
- **Title:** Gracefully handle file picker failures
- **Description:** As a framework operator, I want helpful error messages if I select an invalid directory so that I understand what went wrong
- **Acceptance criteria:**
  - [ ] Error shown if selected path doesn't exist
  - [ ] Error shown if user lacks read permissions on directory
  - [ ] Error shown if requirements folder is missing
  - [ ] Error shown if requirements folder is empty
  - [ ] Each error message explains how to fix the issue
  - [ ] User can retry selection without closing dialog

**US-033: Handle port conflicts**
- **ID:** US-033
- **Title:** Detect when web server port is in use
- **Description:** As a framework operator, I want a clear error message if the web server port is already in use so that I can resolve the conflict
- **Acceptance criteria:**
  - [ ] Server startup detects if port is already bound
  - [ ] Error message: "Port 5000 is already in use. Please stop the other service or set PORT environment variable."
  - [ ] Suggestion to use alternative port: `PORT=5001 python web/server/app.py`
  - [ ] Server exits cleanly without starting if port unavailable
  - [ ] Port conflict detection happens within 1 second of startup

### Testing and validation

**US-034: Integration test for full lifecycle**
- **ID:** US-034
- **Title:** Test complete project lifecycle end-to-end
- **Description:** As a test engineer, I want to verify that the entire lifecycle works so that we can ensure quality before release
- **Acceptance criteria:**
  - [ ] Test creates minimal project with requirements file
  - [ ] Test launches project via web API
  - [ ] Test verifies project appears in dashboard with "Running" status
  - [ ] Test waits for project to complete
  - [ ] Test verifies final status is "Complete"
  - [ ] Test verifies timing data is present
  - [ ] Test verifies log file was written
  - [ ] Test cleans up test project

**US-035: Test process killing**
- **ID:** US-035
- **Title:** Verify processes can be killed reliably
- **Description:** As a test engineer, I want to verify that killing processes works correctly so that users can terminate stuck jobs
- **Acceptance criteria:**
  - [ ] Test launches project
  - [ ] Test sends kill request via API
  - [ ] Test verifies process PID no longer exists
  - [ ] Test verifies status changes to "Killed"
  - [ ] Test verifies no orphaned child processes remain
  - [ ] Test verifies log file is still readable

**US-036: Test log parsing accuracy**
- **ID:** US-036
- **Title:** Verify log parser extracts correct information
- **Description:** As a test engineer, I want to verify log parsing works correctly so that dashboard shows accurate information
- **Acceptance criteria:**
  - [ ] Test creates mock log file with known content
  - [ ] Test verifies parser extracts correct phase
  - [ ] Test verifies parser extracts correct agent
  - [ ] Test verifies parser extracts correct timing data
  - [ ] Test verifies parser extracts correct turn count
  - [ ] Test verifies parser handles incomplete logs
  - [ ] Test verifies parser handles malformed log lines gracefully

**US-037: UI tests for dashboard**
- **ID:** US-037
- **Title:** Verify dashboard UI functionality with Puppeteer
- **Description:** As a test engineer, I want to verify the dashboard UI works correctly so that users have a smooth experience
- **Acceptance criteria:**
  - [ ] Test opens dashboard in headless browser
  - [ ] Test verifies "Start New Project" button is visible
  - [ ] Test clicks button and verifies dialog opens
  - [ ] Test fills in project path and turn allocation
  - [ ] Test clicks Start and verifies project appears in table
  - [ ] Test verifies auto-refresh updates data
  - [ ] Test clicks View Logs and verifies modal opens
  - [ ] Test clicks Kill and verifies confirmation dialog

**US-038: Performance test for many projects**
- **ID:** US-038
- **Title:** Verify system handles 10+ concurrent projects
- **Description:** As a test engineer, I want to verify the system can handle many concurrent projects so that we meet performance targets
- **Acceptance criteria:**
  - [ ] Test launches 10 projects simultaneously
  - [ ] Test verifies all projects start successfully
  - [ ] Test verifies dashboard renders in under 2 seconds
  - [ ] Test verifies log parsing completes in under 100ms per project
  - [ ] Test verifies all projects can be killed without errors
  - [ ] Test verifies no memory leaks occur
  - [ ] Test monitors CPU usage remains reasonable

**US-039: Cross-browser compatibility**
- **ID:** US-039
- **Title:** Verify UI works in multiple browsers
- **Description:** As a test engineer, I want to verify the UI works in different browsers so that users aren't limited to a single browser
- **Acceptance criteria:**
  - [ ] Test runs in Chrome/Chromium
  - [ ] Test runs in Firefox
  - [ ] Test runs in Safari (macOS only)
  - [ ] All core features work in each browser
  - [ ] UI renders consistently across browsers
  - [ ] No browser-specific console errors

**US-040: Test server restart handling**
- **ID:** US-040
- **Title:** Verify process tracking survives server restart
- **Description:** As a test engineer, I want to verify that running processes are correctly tracked after the web server restarts
- **Acceptance criteria:**
  - [ ] Test launches project
  - [ ] Test stops web server
  - [ ] Test verifies SDLC process is still running
  - [ ] Test restarts web server
  - [ ] Test verifies project still shown in dashboard
  - [ ] Test verifies status is still "Running"
  - [ ] Test verifies log parsing resumes correctly
