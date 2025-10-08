# Engineering Tasks - Web Server Interface

**Issue:** #1 - Web Server Interface for SDLC Framework
**Created:** 2025-10-08
**Lead Developer:** Cowboy
**Total Estimated Effort:** 15-18 Claude hours (real execution time)

---

## Technology Stack Decisions

### Backend Framework: **Flask**

**Decision:** Use Flask over FastAPI

**Rationale:**
- ✅ Simpler for this use case (basic REST API + static file serving)
- ✅ Well-established, mature ecosystem
- ✅ Easier synchronous code model (matches subprocess operations)
- ✅ Excellent documentation and community support
- ✅ Lightweight - no unnecessary features
- ❌ FastAPI advantages (async, auto-docs) not needed here

**Alternative Considered:** FastAPI
- Great for async operations, but we're doing subprocess management (inherently sync)
- Auto-generated OpenAPI docs are nice-to-have, not critical
- More complex for simple CRUD operations

**Final Choice:** Flask 3.0+

---

### Frontend Framework: **Vanilla JavaScript**

**Decision:** No framework (React/Vue/etc)

**Rationale:**
- ✅ Simple dashboard with table + dialogs doesn't need framework overhead
- ✅ Faster page load (no bundle compilation)
- ✅ Easier to debug and maintain
- ✅ Modern JavaScript (ES6+) is powerful enough
- ✅ Reduces complexity and dependencies
- ❌ Framework would add unnecessary abstraction

**Alternative Considered:** React
- Overkill for a simple dashboard
- Requires build process (webpack/vite)
- More dependencies to maintain
- Steeper learning curve for contributors

**Final Choice:** Vanilla JavaScript (ES6+) with modern DOM APIs

---

### CSS Framework: **TailwindCSS**

**Decision:** Use Tailwind via CDN

**Rationale:**
- ✅ Utility-first approach = fast development
- ✅ Consistent design tokens
- ✅ Responsive helpers built-in
- ✅ Small footprint when purged
- ✅ No custom CSS needed for most cases
- ✅ Easy to prototype and iterate

**Alternative Considered:** Custom CSS
- More work to maintain
- Harder to keep consistent
- Would require more time

**Alternative Considered:** Bootstrap
- More opinionated components
- Heavier framework
- Less flexible styling

**Final Choice:** TailwindCSS 3.x via CDN (development), purged build (production)

---

### Data Store: **JSON File**

**Decision:** Simple JSON file over SQLite/PostgreSQL

**Rationale:**
- ✅ Sufficient for single-server deployment
- ✅ Human-readable for debugging
- ✅ No database server to manage
- ✅ Easy backup (just copy file)
- ✅ Atomic writes ensure consistency
- ✅ File locking handles concurrency
- ❌ Won't scale to thousands of projects (fine for target: 10-20)

**Future Migration Path:** Can migrate to SQLite if needs grow (similar schema)

**Final Choice:** JSON file with atomic writes and file locking

---

### Process Management: **Python subprocess + psutil**

**Decision:** Use Python subprocess with psutil library

**Rationale:**
- ✅ `subprocess.Popen` is standard library
- ✅ `psutil` adds cross-platform process utilities
- ✅ Process groups prevent orphaned processes
- ✅ Works on macOS and Linux (our targets)
- ✅ Simple and reliable

**Alternative Considered:** Docker containers
- Overkill for local development tool
- Adds complexity and dependencies
- Slower startup times

**Final Choice:** subprocess + psutil

---

### Testing Framework: **pytest + Puppeteer**

**Decision:** pytest (Python) + Puppeteer (JavaScript UI)

**Rationale:**
- ✅ pytest is Python standard, excellent ecosystem
- ✅ Puppeteer is best-in-class for browser automation
- ✅ Both have mature plugin systems
- ✅ Easy to integrate with CI/CD

**Final Choice:** pytest 7.x + Puppeteer 21.x

---

## Task Breakdown by Phase

### **Phase 1: Foundation (5 Claude hours)**

This phase establishes the core infrastructure: web server, process management, and data persistence.

---

#### **Task 1.1: Web Server Foundation**

**Sub-Issue:** 1.1
**Assigned To:** Developer
**Estimated Time:** 2 Claude hours
**Priority:** P0 (Blocking all other work)

**Objectives:**
- Set up Flask application skeleton
- Implement API endpoint structure
- Configure static file serving
- Add error handling and graceful shutdown

**Implementation Details:**
```
/web/
  /server/
    app.py              # Main Flask app
    __init__.py
  /static/
    /css/
      styles.css        # Basic styles (TailwindCSS)
    /js/
      dashboard.js      # Main dashboard logic
    index.html          # Dashboard HTML
  /tests/
    /unit/
      test_api.py       # API endpoint tests
```

**API Endpoints to Create:**
1. `GET /` → Serve index.html
2. `GET /api/health` → Health check (returns 200)
3. `GET /api/projects` → List all projects (empty array initially)
4. `POST /api/projects` → Create project (mock implementation)
5. `DELETE /api/projects/{id}` → Kill project (mock implementation)
6. `GET /api/projects/{id}/logs` → Get logs (mock implementation)
7. `GET /api/projects/{id}/status` → Get status (mock implementation)

**Testing Requirements:**
- ✅ Unit tests for each endpoint (100% coverage)
- ✅ Test port conflict detection
- ✅ Test graceful shutdown
- ✅ Test static file serving
- ✅ Test error response formats

**Acceptance Criteria:**
- [ ] Server starts on port 5000
- [ ] All API endpoints return proper JSON
- [ ] Static files served correctly
- [ ] Environment variable PORT changes port
- [ ] Tests pass with 100% coverage

**Dependencies:** None (foundational task)

---

#### **Task 1.2: Process Manager**

**Sub-Issue:** 1.2
**Assigned To:** Developer
**Estimated Time:** 2 Claude hours
**Priority:** P0 (Required for core functionality)

**Objectives:**
- Launch SDLC processes as background daemons
- Track PIDs and process groups
- Kill processes reliably
- Validate process state

**Implementation Details:**
```python
# /web/server/process_manager.py

class ProcessManager:
    def launch_process(self, project_path: str, max_turns: int,
                       use_git: bool) -> tuple[int, str]:
        """
        Launch SDLC process as daemon.
        Returns: (PID, log_path)
        """
        pass

    def kill_process(self, pid: int) -> bool:
        """
        Kill process and all children.
        Returns: True if killed, False if already dead
        """
        pass

    def validate_process(self, pid: int) -> bool:
        """
        Check if process is still running.
        Returns: True if running, False otherwise
        """
        pass
```

**Technical Requirements:**
- Use `subprocess.Popen` with `start_new_session=True`
- Redirect stdout/stderr to log file
- Use `os.killpg()` to kill process group
- Use `psutil.pid_exists()` for validation
- Handle edge cases (process already dead, invalid PID)

**Modification to run_sdlc.py:**
```python
# Add --daemon flag support
parser.add_argument('--daemon', action='store_true',
                    help='Run in background mode')

if args.daemon:
    # Daemonize process (double fork if needed)
    # Detach from terminal
    # Redirect stdio to /dev/null
    pass
```

**Testing Requirements:**
- ✅ Test launching mock process (use `sleep` command)
- ✅ Test killing process
- ✅ Test process group killing (no orphans)
- ✅ Test validation with running/dead PIDs
- ✅ Test concurrent process launches
- ✅ Test process cleanup

**Acceptance Criteria:**
- [ ] Can launch SDLC process with --daemon flag
- [ ] PID captured correctly
- [ ] Log file created and written to
- [ ] Can kill process by PID
- [ ] No orphaned processes after kill
- [ ] Process validation works
- [ ] Tests pass with 100% coverage

**Dependencies:**
- Task 1.1 (needs server context)

---

#### **Task 1.3: JSON Data Store**

**Sub-Issue:** 1.3
**Assigned To:** Developer
**Estimated Time:** 1 Claude hour
**Priority:** P0 (Required for persistence)

**Objectives:**
- Create simple JSON-based data store
- Implement CRUD operations
- Ensure atomic writes
- Add file locking for concurrency

**Implementation Details:**
```python
# /web/server/data_store.py

class DataStore:
    def __init__(self, data_path: str):
        """Initialize data store at path"""
        pass

    def create_project(self, project_data: dict) -> str:
        """Create project, return UUID"""
        pass

    def get_project(self, project_id: str) -> dict | None:
        """Get project by ID"""
        pass

    def get_all_projects(self) -> list[dict]:
        """Get all projects"""
        pass

    def update_project(self, project_id: str, updates: dict) -> bool:
        """Update project fields"""
        pass

    def delete_project(self, project_id: str) -> bool:
        """Delete project"""
        pass

    def save(self) -> None:
        """Force save to disk (atomic)"""
        pass

    def load(self) -> None:
        """Reload from disk"""
        pass
```

**Data Schema:**
```json
{
  "version": "1.0",
  "projects": [
    {
      "id": "uuid",
      "name": "project-name",
      "path": "/abs/path",
      "pid": 12345,
      "pgid": 12345,
      "git_enabled": true,
      "max_turns": 200,
      "status": "running",
      "start_time": "2025-10-08T10:30:00Z",
      "end_time": null,
      "log_path": "/logs/project_timestamp.log",
      "created_at": "2025-10-08T10:30:00Z",
      "updated_at": "2025-10-08T10:35:00Z"
    }
  ]
}
```

**Atomic Write Pattern:**
```python
import tempfile
import os

def atomic_write(data: dict, path: str):
    fd, tmp_path = tempfile.mkstemp(dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, 'w') as f:
            json.dump(data, f, indent=2)
        os.replace(tmp_path, path)  # Atomic rename
    except:
        os.unlink(tmp_path)
        raise
```

**File Locking:**
```python
import fcntl

def with_file_lock(file_path):
    with open(file_path, 'r+') as f:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX)
        try:
            # Read/write operations
            yield f
        finally:
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)
```

**Testing Requirements:**
- ✅ Test CRUD operations
- ✅ Test atomic writes (simulate interruption)
- ✅ Test concurrent writes (threading)
- ✅ Test invalid JSON handling
- ✅ Test missing file creation
- ✅ Test backup file creation

**Acceptance Criteria:**
- [ ] Creates `/data/` directory if missing
- [ ] All CRUD operations work
- [ ] Writes are atomic (no corruption)
- [ ] File locking prevents concurrent corruption
- [ ] Tests pass with 100% coverage

**Dependencies:**
- Task 1.1 (needs server initialization)

---

### **Phase 2: Core Interface (3.5 Claude hours)**

This phase builds the user-facing dashboard and project start dialog.

---

#### **Task 2.1: Dashboard UI**

**Sub-Issue:** 2.1
**Assigned To:** Fiona (UI Developer)
**Estimated Time:** 2 Claude hours
**Priority:** P1 (Critical UX)

**Objectives:**
- Build main dashboard HTML/CSS
- Implement project table with auto-refresh
- Add status badges and progress indicators
- Create empty state

**UI Components:**
1. **Header**
   - Title: "SDLC Framework Manager"
   - "Start New Project" button (primary CTA)
   - Manual refresh button
   - Status filter dropdown

2. **Projects Table**
   - Columns: Name, Status, Phase, Turns, Time, Actions
   - Color-coded status badges
   - Turn usage progress bars
   - Action buttons (View Logs, Kill)

3. **Empty State**
   - Friendly message when no projects
   - Call-to-action to start first project

**JavaScript Architecture:**
```javascript
// /web/static/js/dashboard.js

class Dashboard {
  constructor() {
    this.projects = [];
    this.autoRefreshInterval = null;
    this.filter = 'all';
    this.sortBy = 'start_time';
  }

  async init() {
    await this.loadProjects();
    this.render();
    this.startAutoRefresh();
    this.attachEventListeners();
  }

  async loadProjects() {
    const res = await fetch('/api/projects');
    this.projects = await res.json();
  }

  render() {
    // Update DOM with current projects
  }

  startAutoRefresh() {
    setInterval(() => this.refresh(), 5000);
  }

  updateElapsedTimes() {
    // Update every second
  }
}
```

**CSS/Styling:**
- Use TailwindCSS via CDN
- Color palette:
  - Running: Green (#10B981)
  - Complete: Blue (#3B82F6)
  - Error: Red (#EF4444)
  - Killed: Gray (#6B7280)

**Testing Requirements (Puppeteer):**
- ✅ Dashboard loads in < 2 seconds
- ✅ Empty state displays correctly
- ✅ Projects table renders
- ✅ Status badges have correct colors
- ✅ Auto-refresh works (every 5 seconds)
- ✅ Manual refresh button works
- ✅ Filter dropdown works
- ✅ Sort by clicking headers
- ✅ Elapsed time updates every second
- ✅ Screenshots captured

**Acceptance Criteria:**
- [ ] Dashboard loads successfully
- [ ] Empty state shown when no projects
- [ ] Table displays all projects
- [ ] Status colors correct
- [ ] Auto-refresh working
- [ ] All interactions functional
- [ ] Responsive design (1280px+)
- [ ] E2E tests pass with screenshots

**Dependencies:**
- Task 1.1 (API endpoints)
- Task 1.3 (data store)

---

#### **Task 2.2: Project Start Dialog**

**Sub-Issue:** 2.2
**Assigned To:** Fiona (UI Developer)
**Estimated Time:** 1.5 Claude hours
**Priority:** P1 (Critical UX)

**Objectives:**
- Create modal dialog for starting projects
- Implement file picker for directory selection
- Add Git detection
- Add turn allocation input
- Add validation before launch

**Dialog Components:**
1. **File Picker**
   - HTML5 directory input or text field
   - Display selected path
   - Validation errors

2. **Git Detection**
   - Auto-detect `.git` folder
   - Show "Git Repository: Yes/No"

3. **Turn Allocation**
   - Numeric input (default: 200)
   - Quick-select buttons (200, 400)
   - Range validation (50-1000)

4. **Requirements Validation**
   - Check `/requirements/` folder
   - List found files
   - Error if missing

**JavaScript Implementation:**
```javascript
// /web/static/js/dialog.js

class ProjectStartDialog {
  constructor() {
    this.projectPath = null;
    this.gitEnabled = false;
    this.maxTurns = 200;
  }

  async open() {
    // Show modal
  }

  async onDirectorySelected(path) {
    // Validate, detect Git, check requirements
    await this.validateDirectory(path);
    await this.detectGit(path);
    await this.checkRequirements(path);
  }

  async startProject() {
    const response = await fetch('/api/projects', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        path: this.projectPath,
        git_enabled: this.gitEnabled,
        max_turns: this.maxTurns
      })
    });

    if (response.ok) {
      this.close();
      dashboard.refresh();
    }
  }
}
```

**Backend API Endpoints (to add to app.py):**
1. `POST /api/validate-directory` → Check if path exists
2. `POST /api/detect-git` → Check for `.git` folder
3. `POST /api/check-requirements` → List requirement files

**Testing Requirements (Puppeteer):**
- ✅ Dialog opens on button click
- ✅ Can select directory
- ✅ Git detection works
- ✅ Turn allocation validates
- ✅ Requirements validation works
- ✅ Start button disabled until valid
- ✅ Project launches successfully
- ✅ Dialog closes after launch
- ✅ Error states display correctly

**Acceptance Criteria:**
- [ ] Dialog opens/closes correctly
- [ ] File picker works
- [ ] Git detection automatic
- [ ] Turn input validates
- [ ] Requirements checked
- [ ] Start button validation
- [ ] E2E tests pass

**Dependencies:**
- Task 2.1 (dashboard button)
- Task 1.2 (process launch)
- Task 1.3 (data store)

---

### **Phase 3: Log Integration (5.5 Claude hours)**

This phase integrates log parsing and viewing capabilities.

---

#### **Task 3.1: Log Parser**

**Sub-Issue:** 3.1
**Assigned To:** Developer
**Estimated Time:** 2 Claude hours
**Priority:** P1 (Required for monitoring)

**Objectives:**
- Parse SDLC log files for structured data
- Extract phase, agent, timing, turns
- Handle incomplete logs (running processes)
- Optimize for large files (100MB+)

**Parser Output Structure:**
```python
{
  "current_phase": "Development",
  "current_agent": "Developer",
  "status": "running",
  "turns_used": 120,
  "turns_allocated": 200,
  "start_time": "2025-10-08T10:30:00Z",
  "elapsed_ms": 930000,
  "agents": [
    {"name": "Tanya", "total_duration_ms": 120000, "task_count": 1},
    {"name": "Cowboy", "total_duration_ms": 450000, "task_count": 3}
  ],
  "phases": [
    {"name": "Requirements", "duration_ms": 120000, "agent": "Tanya"},
    {"name": "Development", "duration_ms": 630000, "agent": "Developer", "in_progress": true}
  ],
  "errors": [
    {"timestamp": "2025-10-08T10:35:00Z", "message": "Build failed"}
  ]
}
```

**Log Markers to Parse:**
```
[PHASE] <phase_name>
[AGENT] <agent_name>
[TIMING] agent=<name> task=<desc> duration_ms=<ms>
[TURNS] used=<count> allocated=<total>
[COMPLETE]
[ERROR] <message>
```

**Performance Optimization:**
```python
# Tail reading for running processes
def read_log_tail(log_path: str, lines: int = 1000) -> list[str]:
    """Read last N lines efficiently"""
    # Seek to end, read backwards
    pass

# Incremental parsing
class LogParser:
    def __init__(self, log_path):
        self.last_position = 0
        self.cached_result = None

    def parse(self):
        # Only read new lines since last_position
        # Update cached_result
        pass
```

**Testing Requirements:**
- ✅ Parse all markers correctly
- ✅ Handle incomplete logs
- ✅ Handle malformed lines
- ✅ Performance test (100MB in <100ms)
- ✅ Incremental parsing works
- ✅ Concurrent access safe

**Acceptance Criteria:**
- [ ] Parses all log markers
- [ ] Extracts timing data
- [ ] Handles large files (100MB)
- [ ] Tail reading efficient
- [ ] Tests pass with 100% coverage

**Dependencies:**
- Task 3.2 (framework must emit logs)

---

#### **Task 3.2: Framework Structured Logging**

**Sub-Issue:** 3.2
**Assigned To:** Developer
**Estimated Time:** 2 Claude hours
**Priority:** P1 (Required for log parser)

**Objectives:**
- Modify SDLC framework to emit structured logs
- Add timing instrumentation
- Add turn tracking
- Add --daemon flag support

**Modifications to run_sdlc.py:**
```python
# Add --daemon flag
parser.add_argument('--daemon', action='store_true')

if args.daemon:
    # Daemonize (double fork)
    # Detach from terminal
    # stdout/stderr redirected by process manager
    pass
```

**Modifications to orchestrator.py:**
```python
async def run_sdlc(self, issue_number: str):
    print(f"[STATUS] Starting SDLC for issue #{issue_number}")

    print(f"[PHASE] Requirements")
    start = time.time()
    await self._phase_create_prd(issue_number)
    duration_ms = int((time.time() - start) * 1000)
    print(f"[TIMING] agent=Tanya task=\"Create PRD\" duration_ms={duration_ms}")

    print(f"[PHASE] Planning")
    # ... continue for all phases

    print(f"[COMPLETE] SDLC finished successfully")
```

**Timing Decorator:**
```python
def log_timing(agent_name: str, task: str):
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            print(f"[AGENT] {agent_name}")
            start = time.time()
            try:
                result = await func(*args, **kwargs)
                duration_ms = int((time.time() - start) * 1000)
                print(f"[TIMING] agent={agent_name} task=\"{task}\" duration_ms={duration_ms}")
                return result
            except Exception as e:
                duration_ms = int((time.time() - start) * 1000)
                print(f"[TIMING] agent={agent_name} task=\"{task}\" duration_ms={duration_ms}")
                raise
        return wrapper
    return decorator
```

**Testing Requirements:**
- ✅ Test log markers emitted
- ✅ Test timing accuracy
- ✅ Test daemon mode works
- ✅ Test backward compatibility

**Acceptance Criteria:**
- [ ] All markers emitted correctly
- [ ] Timing data accurate
- [ ] Daemon mode works
- [ ] Existing functionality unchanged
- [ ] Tests pass

**Dependencies:**
- None (modifies existing framework)

---

#### **Task 3.3: Log Viewer UI**

**Sub-Issue:** 3.3
**Assigned To:** Fiona (UI Developer)
**Estimated Time:** 1.5 Claude hours
**Priority:** P1 (Important UX)

**Objectives:**
- Create modal log viewer
- Add syntax highlighting
- Add auto-scroll for running processes
- Add search functionality

**Viewer Features:**
1. **Modal Overlay**
   - Opens on "View Logs" click
   - Closes with X, Esc, or background click

2. **Log Display**
   - Monospace font
   - Syntax highlighting (timestamps, markers)
   - Line numbers (optional)

3. **Auto-scroll**
   - Enabled by default for running processes
   - Toggle button
   - Re-enables when scrolled to bottom

4. **Search**
   - Search input
   - Highlight matches
   - Jump to next/previous

5. **Actions**
   - Copy to clipboard
   - Download as .txt
   - Refresh

**JavaScript Implementation:**
```javascript
class LogViewer {
  constructor(projectId) {
    this.projectId = projectId;
    this.autoScroll = true;
  }

  async open() {
    await this.loadLogs();
    this.render();
    if (this.isRunning()) {
      this.startAutoRefresh();
    }
  }

  highlightSyntax(text) {
    // Highlight [PHASE], [AGENT], [TIMING], etc.
    text = text.replace(/(\[PHASE\])/g, '<span class="marker-phase">$1</span>');
    // ... more highlighting
    return text;
  }

  async copyToClipboard() {
    await navigator.clipboard.writeText(this.logs);
  }

  downloadLogs() {
    const blob = new Blob([this.logs], {type: 'text/plain'});
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${this.projectName}_logs.txt`;
    a.click();
  }
}
```

**Backend API Endpoint:**
- `GET /api/projects/{id}/logs` → Return log content

**Testing Requirements (Puppeteer):**
- ✅ Modal opens/closes
- ✅ Logs displayed
- ✅ Syntax highlighting works
- ✅ Auto-scroll works
- ✅ Search works
- ✅ Copy/download work

**Acceptance Criteria:**
- [ ] Modal opens on button click
- [ ] Logs render with highlighting
- [ ] Auto-scroll functional
- [ ] Search works
- [ ] Copy/download work
- [ ] E2E tests pass

**Dependencies:**
- Task 2.1 (dashboard button)
- Task 3.1 (log parser)

---

### **Phase 4: Timing and Metrics (2 Claude hours)**

This phase adds detailed timing breakdown displays.

---

#### **Task 4.1: Timing Display UI**

**Sub-Issue:** 4.1
**Assigned To:** Fiona (UI Developer)
**Estimated Time:** 2 Claude hours
**Priority:** P2 (Nice-to-have, high value)

**Objectives:**
- Create expandable project rows
- Show timing breakdown by agent
- Show timing breakdown by phase
- Show turn optimization recommendations

**Expandable Row Components:**
1. **Summary Stats**
   - Total time, turns used/allocated, efficiency

2. **Agent Breakdown Table**
   - Agent name, time, percentage, tasks
   - Visual progress bars

3. **Phase Breakdown Table**
   - Phase name, time, percentage, agent

4. **Turn Optimization**
   - Allocated vs used comparison
   - Efficiency rating
   - Recommendation for next time

**JavaScript Implementation:**
```javascript
class TimingDisplay {
  async toggle(projectId) {
    if (this.expanded[projectId]) {
      this.collapse(projectId);
    } else {
      await this.expand(projectId);
    }
  }

  async expand(projectId) {
    const timing = await this.fetchTiming(projectId);
    this.render(timing);
  }

  renderAgentBreakdown(agents, totalTime) {
    return agents.map(agent => {
      const pct = (agent.total_duration_ms / totalTime) * 100;
      return `
        <tr>
          <td>${agent.name}</td>
          <td>${this.formatTime(agent.total_duration_ms)}</td>
          <td>${pct.toFixed(0)}%</td>
          <td>${this.renderBar(pct)}</td>
        </tr>
      `;
    }).join('');
  }

  formatTime(ms) {
    if (ms < 1000) return `${ms}ms`;
    if (ms < 60000) return `${(ms/1000).toFixed(0)}s`;
    const m = Math.floor(ms / 60000);
    const s = Math.floor((ms % 60000) / 1000);
    return `${m}m ${s}s`;
  }
}
```

**Backend API Endpoint:**
- `GET /api/projects/{id}/timing` → Return timing breakdown

**Testing Requirements (Puppeteer):**
- ✅ Click to expand/collapse
- ✅ Timing data displays
- ✅ Agent breakdown correct
- ✅ Phase breakdown correct
- ✅ Optimization shows for completed

**Acceptance Criteria:**
- [ ] Rows expand/collapse
- [ ] Timing data accurate
- [ ] Visual bars render
- [ ] Recommendations calculated
- [ ] E2E tests pass

**Dependencies:**
- Task 2.1 (dashboard rows)
- Task 3.1 (log parser for timing data)

---

### **Phase 5: Testing and Polish (3-4 Claude hours)**

This phase completes comprehensive testing and documentation.

---

#### **Task 5.1: Integration Testing and Documentation**

**Sub-Issue:** 5.1
**Assigned To:** Terry (Test Engineer) + Developer
**Estimated Time:** 3 Claude hours
**Priority:** P0 (Must complete before release)

**Objectives:**
- Write comprehensive integration tests
- Write E2E tests with Puppeteer
- Run full test suite and capture screenshots
- Write user and API documentation

**Test Suites to Create:**

1. **Unit Tests (pytest)**
   - `/web/tests/unit/test_data_store.py`
   - `/web/tests/unit/test_process_manager.py`
   - `/web/tests/unit/test_log_parser.py`
   - `/web/tests/unit/test_api_endpoints.py`

2. **Integration Tests (pytest)**
   - `/web/tests/integration/test_api_integration.py`
   - `/web/tests/integration/test_process_lifecycle.py`
   - `/web/tests/integration/test_server_restart.py`

3. **E2E Tests (Puppeteer)**
   - `/web/tests/e2e/test_dashboard_ui.js`
   - `/web/tests/e2e/test_project_start_dialog.js`
   - `/web/tests/e2e/test_log_viewer.js`
   - `/web/tests/e2e/test_timing_display.js`
   - `/web/tests/e2e/test_full_user_journey.js`

4. **Performance Tests (pytest)**
   - `/web/tests/performance/test_api_performance.py`
   - `/web/tests/performance/test_log_parsing_performance.py`

**Critical Test Scenarios:**
1. ✅ Full project lifecycle (start → monitor → complete)
2. ✅ Multi-project concurrency (5 projects)
3. ✅ Process termination (no orphans)
4. ✅ Server restart resilience
5. ✅ Error handling (invalid projects)

**Documentation to Create:**
1. `/web/docs/INSTALLATION.md` - Setup guide
2. `/web/docs/USER_GUIDE.md` - How to use interface
3. `/web/docs/API.md` - API reference
4. `/web/docs/DEVELOPMENT.md` - Developer guide

**Screenshot Capture:**
- Dashboard empty state
- Dashboard with projects
- Project start dialog
- Log viewer
- Timing breakdown
- All error states

**Testing Requirements:**
- ✅ All tests pass
- ✅ 100% code coverage
- ✅ Screenshots captured
- ✅ Performance benchmarks met
- ✅ Documentation complete

**Acceptance Criteria:**
- [ ] All unit tests pass (100% coverage)
- [ ] All integration tests pass
- [ ] All E2E tests pass
- [ ] Performance tests pass
- [ ] Screenshots captured and reviewed
- [ ] Documentation complete
- [ ] Build script works end-to-end

**Dependencies:**
- All previous tasks (1.1-4.1)

---

## Task Dependencies Graph

```
Phase 1 (Foundation):
  1.1 (Web Server) → [No dependencies]
    ↓
  1.2 (Process Manager) → Depends on 1.1
    ↓
  1.3 (Data Store) → Depends on 1.1

Phase 2 (Core Interface):
  2.1 (Dashboard UI) → Depends on 1.1, 1.3
    ↓
  2.2 (Project Dialog) → Depends on 2.1, 1.2, 1.3

Phase 3 (Log Integration):
  3.2 (Framework Logging) → [No dependencies on web tasks]
    ↓
  3.1 (Log Parser) → Depends on 3.2
    ↓
  3.3 (Log Viewer) → Depends on 2.1, 3.1

Phase 4 (Timing):
  4.1 (Timing Display) → Depends on 2.1, 3.1

Phase 5 (Testing):
  5.1 (Testing & Docs) → Depends on ALL previous tasks (1.1-4.1)
```

---

## Parallel Execution Strategy

**Week 1 - Day 1-2 (Foundation)**
- Developer: Tasks 1.1, 1.2, 1.3 (sequential, 5 hours)

**Week 1 - Day 3-4 (UI + Logging)**
- Fiona: Tasks 2.1, 2.2 (sequential, 3.5 hours)
- Developer: Tasks 3.2, 3.1 (sequential, 4 hours)
- **Parallel execution saves time**

**Week 1 - Day 5 (Integration)**
- Fiona: Tasks 3.3, 4.1 (sequential, 3.5 hours)
- Developer: Support Fiona, fix any bugs

**Week 2 - Day 1-2 (Testing)**
- Terry: Task 5.1 (3 hours)
- Developer: Fix bugs found by Terry

**Total Calendar Time:** ~7 days with parallel work
**Total Claude Hours:** 15-18 hours (real execution time)

---

## Engineer Assignments Summary

### **Developer (Backend Focus)**
**Tasks:** 1.1, 1.2, 1.3, 3.1, 3.2
**Total Time:** 11 Claude hours

**Responsibilities:**
- Flask application setup
- Process management implementation
- Data store with atomic writes
- Log parser optimization
- Framework logging modifications
- Unit test coverage (100%)
- API endpoint implementation

**Key Deliverables:**
- Working web server with all API endpoints
- Reliable process launching and killing
- Fast log parsing (100MB in <100ms)
- 100% test coverage on all backend code

---

### **Fiona (UI Developer)**
**Tasks:** 2.1, 2.2, 3.3, 4.1
**Total Time:** 7 Claude hours

**Responsibilities:**
- Dashboard HTML/CSS/JS implementation
- Project start dialog with validation
- Log viewer with syntax highlighting
- Timing display with expandable rows
- E2E tests with Puppeteer
- Screenshots for all UI states
- Responsive design (1280px+)

**Key Deliverables:**
- Clean, usable dashboard interface
- Smooth UX for all interactions
- All E2E tests passing
- Screenshots demonstrating functionality

---

### **Terry (Test Engineer)**
**Tasks:** 5.1
**Total Time:** 3 Claude hours

**Responsibilities:**
- Write comprehensive test suites
- Run all tests and capture results
- Create test reports with screenshots
- Verify 100% coverage
- Document test procedures
- Set up CI/CD integration

**Key Deliverables:**
- All tests passing
- 100% code coverage verified
- Screenshots of all UI states
- Test execution documentation
- CI/CD pipeline configuration

---

### **Colin (Code Reviewer)**
**Tasks:** Review all pull requests
**Total Time:** 2 Claude hours (across all reviews)

**Responsibilities:**
- Review code quality
- Verify test coverage
- Check for security issues
- Ensure best practices
- Approve for merge

**Key Deliverables:**
- Code review feedback
- Security approval
- Quality gate enforcement

---

## Success Metrics

This project is complete when:

- ✅ All 11 tasks completed (1.1-5.1)
- ✅ 100% test coverage achieved
- ✅ Build passes without errors
- ✅ All E2E tests pass
- ✅ Screenshots captured for all UI states
- ✅ Documentation complete
- ✅ Colin approves code
- ✅ Tony (QA) signs off
- ✅ Can launch 10 concurrent projects
- ✅ Dashboard loads in < 2 seconds
- ✅ Log parsing handles 100MB in < 100ms
- ✅ No memory leaks
- ✅ No zombie processes

---

## Risk Mitigation

### **Risk: Process management doesn't work on macOS**
**Mitigation:** Use `psutil` library (cross-platform), test early

### **Risk: Log parsing too slow**
**Mitigation:** Implement tail-reading and caching, benchmark early

### **Risk: UI is clunky**
**Mitigation:** Fiona reviews designs with team before implementation

### **Risk: Tests don't reach 100% coverage**
**Mitigation:** Write tests alongside code, not after

### **Risk: Integration issues between components**
**Mitigation:** Integration tests written early, run frequently

---

## Notes for Implementation

1. **Write tests FIRST or alongside code** - Not after!
2. **100% coverage is mandatory** - Build fails otherwise
3. **Keep it simple** - Don't over-engineer
4. **Performance matters** - Benchmark early
5. **Document as you go** - Not at the end
6. **Review often** - Don't wait for final PR
7. **User experience first** - Make it usable, not just functional

---

## Conclusion

This engineering plan provides clear task breakdown, technology decisions, and assignments for building the Web Server Interface. Each task has defined scope, acceptance criteria, and test requirements. Following this plan ensures we deliver a production-ready interface with 100% test coverage.

**Next Steps:**
1. Review this plan with the team
2. Developer starts Task 1.1 (Web Server Foundation)
3. Daily standups to track progress
4. Adjust timeline if needed based on actual execution time

Let's build something great! 🚀
