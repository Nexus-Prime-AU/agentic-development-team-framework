# Autonomous SDLC Framework - User Guide

**Version:** 1.0.0
**Last Updated:** 2025-10-05
**Framework:** Anthropic Agent SDK

## Table of Contents

1. [Introduction](#introduction)
2. [Quick Start](#quick-start)
3. [Installation](#installation)
4. [Basic Concepts](#basic-concepts)
5. [Creating Requirements Files](#creating-requirements-files)
6. [Running the Framework](#running-the-framework)
7. [Monitoring Progress](#monitoring-progress)
8. [Understanding Results](#understanding-results)
9. [Advanced Features](#advanced-features)
10. [Best Practices](#best-practices)
11. [Common Use Cases](#common-use-cases)

---

## Introduction

The Autonomous SDLC Framework is a comprehensive system that automates the entire Software Development Lifecycle (SDLC) from requirements to verified, production-ready code. It uses specialized AI agents to handle each phase of development, from requirements analysis through testing and validation.

### What Does It Do?

The framework takes a requirements document (like a GitHub issue) and autonomously:

1. **Analyzes Requirements** - Creates a comprehensive Product Requirements Document (PRD)
2. **Plans Development** - Breaks down work into specific engineering tasks
3. **Implements Code** - Writes the actual code changes
4. **Reviews Code** - Performs security and quality review
5. **Creates Tests** - Generates comprehensive test cases
6. **Executes Tests** - Runs tests and captures validation screenshots
7. **Validates Results** - Confirms all success criteria are met
8. **Reports Completion** - Generates a detailed completion report

### Key Benefits

- **Fully Autonomous**: No manual intervention required for standard development workflows
- **Consistent Quality**: Every process follows the same rigorous SDLC standards
- **Complete Audit Trail**: Full logging and documentation of all decisions
- **Built-in Validation**: Screenshot evidence proves success criteria are met
- **Error Recovery**: Robust handling of failures with ability to resume

---

## Quick Start

Get up and running in 5 minutes:

### 1. Install Dependencies

```bash
cd "/Users/shanespeering/Dev/dev team 1a"
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure API Key

```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

### 3. Create a Requirements File

```bash
cat > requirements/001.txt << 'EOF'
Title: Add User Login Feature

## Description
Implement a basic user login system with email and password authentication.

## Requirements
- Users can log in with email and password
- Invalid credentials show error message
- Successful login redirects to dashboard

## Success Criteria
- Login form accepts email and password
- Valid credentials authenticate successfully
- Invalid credentials show error message
- User session persists after login
EOF
```

### 4. Run the Framework

```bash
python run_sdlc.py --issue 001
```

### 5. Monitor and Review

Watch the logs:
```bash
tail -f logs/001/process.log
```

Review the completion report:
```bash
cat issues/issue-001-add-user-login-feature/completion-report.md
```

That's it! The framework will autonomously complete the entire SDLC process.

---

## Working with External Projects

The framework can operate on **external projects** separate from where the framework itself is installed. This allows you to keep the framework in one directory and generate code in your actual project directories.

### Option 1: Configure in config.yaml (Recommended)

Edit `config/config.yaml` to point to your project:

```yaml
project:
  repository_path: "/Users/you/Dev/your-actual-project"
  source_directory: "src"
  test_directory: "tests"
  documentation_directory: "docs"
```

Then run normally:
```bash
python run_sdlc.py --issue 001
```

**Code will be generated in `/Users/you/Dev/your-actual-project/src/`**
**Framework artifacts stay in framework directory (logs, screenshots, etc.)**

### Option 2: Specify in Requirements File

You can override the project path per-requirement by adding to your requirements file:

```
Title: Add New Feature
Project: /Users/you/Dev/different-project
Source Directory: lib
Test Directory: __tests__

## Description
...
```

This allows different issues to target different projects!

### Option 3: Work on Framework Itself

To work on the framework's own code (default behavior):

```yaml
project:
  repository_path: "/Users/shanespeering/Dev/dev team 1a"
  source_directory: "src"
  test_directory: "tests"
```

### Example: Complete External Project Workflow

```bash
# 1. Configure external project
cp config/config.example-external-project.yaml config/config.yaml
# Edit config.yaml to point to your project

# 2. Create requirements
cat > requirements/123.txt << 'EOF'
Title: Add User Dashboard
Project: /Users/you/Dev/my-app

## Description
Create a user dashboard with profile information and activity feed.

## Success Criteria
- Dashboard displays user profile
- Activity feed shows recent actions
- Dashboard is responsive
EOF

# 3. Run SDLC
python run_sdlc.py --issue 123

# 4. Check results
# Code generated in: /Users/you/Dev/my-app/src/
# Tests generated in: /Users/you/Dev/my-app/tests/
# Documentation in: /Users/shanespeering/Dev/dev team 1a/issues/issue-123-*/
```

### What Goes Where

When working with external projects:

**Target Project Directory** (`project.repository_path`):
- Generated source code → `{repository_path}/{source_directory}/`
- Generated tests → `{repository_path}/{test_directory}/`
- Git commits and branches → In project repository

**Framework Directory** (`framework.working_directory`):
- Requirements files → `{working_directory}/requirements/`
- Logs → `{working_directory}/logs/`
- Screenshots → `{working_directory}/screenshots/`
- PRDs and documentation → `{working_directory}/issues/`
- Context storage → `{working_directory}/context_storage/`

This separation keeps framework artifacts separate from your project code!

---

## Installation

### Prerequisites

Before installing, ensure you have:

- **Python 3.10 or higher** - Check with `python --version`
- **Git** - For repository operations
- **Anthropic API Key** - Sign up at https://console.anthropic.com/
- **10GB+ Disk Space** - For logs, artifacts, and screenshots

### Step-by-Step Installation

#### 1. Navigate to Framework Directory

```bash
cd "/Users/shanespeering/Dev/dev team 1a"
```

#### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # macOS/Linux
# or
.\venv\Scripts\activate   # Windows
```

#### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `anthropic` - Anthropic API client
- `pydantic` - Configuration validation
- `pyyaml` - YAML configuration parsing
- `watchdog` - File system monitoring
- `GitPython` - Git operations
- Additional utilities for logging, testing, etc.

#### 4. Configure Anthropic API

Choose one method:

**Method A: Environment Variable**
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

**Method B: .env File**
```bash
echo "ANTHROPIC_API_KEY=sk-ant-..." > .env
```

**Method C: Configuration File** (Not recommended - less secure)
```yaml
# In config/config.yaml
api:
  anthropic_key: "sk-ant-..."
```

#### 5. Verify Installation

```bash
python verify_agents.py
```

You should see:
```
✓ Configuration loaded successfully
✓ All agents loaded and mapped
✓ Directory structure verified
✓ Framework ready
```

### Troubleshooting Installation

**Issue: Python version too old**
```bash
# Install Python 3.10+ using pyenv
pyenv install 3.10.0
pyenv local 3.10.0
```

**Issue: Missing dependencies**
```bash
# Reinstall all dependencies
pip install --force-reinstall -r requirements.txt
```

**Issue: API key not recognized**
```bash
# Verify key is set
echo $ANTHROPIC_API_KEY
# Should print your key
```

---

## Basic Concepts

### The SDLC Process

The framework implements a standardized SDLC workflow:

```
┌─────────────────┐
│  Requirements   │ ← You provide this
└────────┬────────┘
         │
         ├─→ Product Specialist creates PRD
         │
         ├─→ Lead Developer plans tasks
         │
         ├─→ Developer implements code
         │
         ├─→ Code Reviewer reviews changes
         │
         ├─→ Tester creates test cases
         │
         ├─→ QA Tester executes tests
         │
         ├─→ Engineering Manager validates
         │
         ▼
┌─────────────────┐
│ Completion      │ ← Framework outputs
│ Report          │
└─────────────────┘
```

### Agent Roles

The framework uses specialized agents for each role:

| Agent | Role | Responsibilities |
|-------|------|------------------|
| **Tanya** | Product Specialist | Creates PRDs from requirements |
| **Cowboy** | Lead Developer | Plans tasks and implements code |
| **Colin** | Code Reviewer | Reviews for security and quality |
| **Terry** | Tester | Creates comprehensive test cases |
| **Tony** | QA Tester | Executes tests and validates criteria |
| **Claude** | Engineering Manager | Orchestrates the entire process |

You can customize these mappings in `config/agents_mapping.yaml`.

### Artifacts

The framework generates several types of artifacts:

| Artifact | Location | Purpose |
|----------|----------|---------|
| **PRD** | `issues/issue-NNN-title/PRD.md` | Detailed requirements document |
| **Tasks** | `issues/issue-NNN-title/engineering-tasks.md` | Engineering task breakdown |
| **Code Review** | `issues/issue-NNN-title/code-review.md` | Security and quality review |
| **Test Cases** | `issues/issue-NNN-title/test-cases.md` | Test scenarios |
| **Test Results** | `issues/issue-NNN-title/test-results.md` | Test execution results |
| **Screenshots** | `screenshots/NNN/` | Visual validation evidence |
| **Completion Report** | `issues/issue-NNN-title/completion-report.md` | Final summary |
| **Logs** | `logs/NNN/` | Detailed execution logs |

### Success Criteria

Success criteria are specific, measurable requirements that must be validated:

**Good Success Criteria:**
```markdown
## Success Criteria
- User can log in with valid email and password
- Invalid credentials display error message
- Login page is responsive on mobile devices
- Session persists after browser refresh
```

**Poor Success Criteria:**
```markdown
## Success Criteria
- Login works
- Everything functions properly
```

The framework uses success criteria to:
1. Guide implementation
2. Generate test cases
3. Capture validation screenshots
4. Verify completion

---

## Creating Requirements Files

Requirements files are the primary input to the framework. They define what needs to be built.

### File Naming Convention

Place requirements files in the `requirements/` directory with this naming:

```
requirements/{ISSUE_NUMBER}.txt
```

Examples:
- `requirements/001.txt`
- `requirements/123.txt`
- `requirements/1548.txt`

The issue number becomes the process ID and is used throughout the system.

### Requirements File Format

Use this template:

```markdown
Title: Brief, descriptive title (50 chars or less)

## Description
Detailed explanation of what needs to be built and why.
Provide context, background, and user stories.

## Requirements
- Specific requirement 1
- Specific requirement 2
- Technical constraint or consideration
- Integration requirement

## Success Criteria
- Measurable criterion 1 (will be validated with screenshot)
- Measurable criterion 2
- Testable criterion 3
- Observable criterion 4

## Additional Instructions
Any special instructions, constraints, or preferences:
- Use specific libraries or frameworks
- Follow particular architectural patterns
- Security requirements
- Performance targets
```

### Example: Simple Feature

```markdown
Title: Add Dark Mode Toggle

## Description
Users want the ability to switch between light and dark themes.
This should persist across sessions and apply to all pages.

## Requirements
- Toggle button in navigation bar
- Saves preference to localStorage
- Applies theme to all components
- Default to system preference on first visit

## Success Criteria
- Dark mode toggle visible in navigation
- Clicking toggle switches theme immediately
- Theme preference persists after page reload
- All text remains readable in both themes

## Additional Instructions
Use CSS variables for theming.
Ensure WCAG AA contrast ratios in both modes.
```

### Example: Bug Fix

```markdown
Title: Fix Search Results Pagination

## Description
Currently, clicking page 2+ in search results returns to page 1.
Users report frustration with inability to browse beyond first page.

## Requirements
- Fix pagination query parameter handling
- Maintain search query across page changes
- Update URL to reflect current page
- Ensure browser back button works correctly

## Success Criteria
- Clicking page 2 shows second page of results
- Search query persists across pagination
- URL updates to include page number
- Browser back/forward buttons work correctly

## Additional Instructions
Investigate root cause in routing logic.
Add unit tests for pagination component.
```

### Example: Complex Feature

```markdown
Title: Implement Real-time Notifications

## Description
Build a real-time notification system to keep users informed
of important events (messages, mentions, system alerts).

## Requirements
- WebSocket connection for real-time updates
- Notification bell icon with unread count
- Dropdown panel showing recent notifications
- Mark as read functionality
- Link to relevant content from notification
- Notification preferences page
- Email fallback for offline users

## Success Criteria
- Notification bell shows unread count
- New notifications appear in real-time
- Clicking notification navigates to relevant page
- Mark as read updates count immediately
- Preferences page allows enabling/disabling channels
- Email notifications sent when user offline > 5 minutes

## Additional Instructions
Use Socket.IO for WebSocket implementation.
Store notifications in PostgreSQL.
Implement rate limiting to prevent spam.
Follow existing notification design patterns.
```

### Tips for Writing Good Requirements

**Be Specific**
❌ Bad: "Make the app faster"
✅ Good: "Reduce page load time to under 2 seconds"

**Make Success Criteria Testable**
❌ Bad: "Users should be happy"
✅ Good: "User can complete checkout in under 60 seconds"

**Include Context**
❌ Bad: "Add export button"
✅ Good: "Add CSV export button to data table to allow users to download reports for offline analysis"

**Specify Constraints**
❌ Bad: "Implement authentication"
✅ Good: "Implement JWT-based authentication using bcrypt for password hashing"

---

## Running the Framework

The framework provides multiple ways to trigger SDLC processes.

### Command-Line Usage

#### Basic Usage

**Run from requirements file:**
```bash
python run_sdlc.py --requirements requirements/001.txt
```

**Run from issue number:**
```bash
python run_sdlc.py --issue 001
```

#### Advanced Options

**Custom configuration:**
```bash
python run_sdlc.py --issue 001 --config /path/to/custom-config.yaml
```

**Recover interrupted process:**
```bash
python run_sdlc.py --recover 001
```

**List all processes:**
```bash
python run_sdlc.py --list
```

### Programmatic Usage

You can also use the framework programmatically:

```python
import asyncio
from run_sdlc import SDLCFramework

async def main():
    # Initialize framework
    framework = SDLCFramework()

    # Run from requirements file
    success = await framework.run_from_requirements_file(
        "requirements/001.txt"
    )

    if success:
        print("Process completed successfully!")
    else:
        print("Process failed - check logs")

if __name__ == "__main__":
    asyncio.run(main())
```

### File Watching Mode

For continuous operation, use file watching:

```python
from src.requirements.processor import RequirementsProcessor
from run_sdlc import SDLCFramework
import asyncio

async def watch_requirements():
    framework = SDLCFramework()
    processor = RequirementsProcessor()

    # Watch for new files
    processor.watch_directory(
        "requirements/",
        callback=framework.run_from_requirements_file
    )

asyncio.run(watch_requirements())
```

### Batch Processing

Process multiple requirements files:

```bash
# Process all .txt files in requirements/
for file in requirements/*.txt; do
    python run_sdlc.py --requirements "$file"
done
```

Or programmatically:

```python
import asyncio
from pathlib import Path
from run_sdlc import SDLCFramework

async def batch_process():
    framework = SDLCFramework()
    requirements_dir = Path("requirements")

    for req_file in requirements_dir.glob("*.txt"):
        print(f"Processing {req_file}...")
        success = await framework.run_from_requirements_file(str(req_file))

        if not success:
            print(f"Failed: {req_file}")

asyncio.run(batch_process())
```

---

## Monitoring Progress

The framework provides several ways to monitor ongoing processes.

### Real-Time Log Monitoring

**Watch consolidated process log:**
```bash
tail -f logs/{ISSUE_NUMBER}/process.log
```

**Watch specific agent:**
```bash
tail -f logs/{ISSUE_NUMBER}/Cowboy.log
```

**Watch error log:**
```bash
tail -f logs/{ISSUE_NUMBER}/errors.log
```

**JSON formatted output (for parsing):**
```bash
tail -f logs/{ISSUE_NUMBER}/process.log | jq '.'
```

### Log Structure

Logs use structured JSON format:

```json
{
  "timestamp": "2025-10-05T14:30:00.000Z",
  "level": "INFO",
  "logger": "SDLCManager",
  "message": "Phase transition: prd_generation -> prd_complete",
  "process_id": "001",
  "phase": "prd_complete",
  "correlation_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Status Files

The framework writes status files for easy polling:

```bash
# Check current status
cat logs/{ISSUE_NUMBER}/status.txt
```

Status file content:
```json
{
  "process_id": "001",
  "status": "running",
  "current_phase": "implementation",
  "progress": 45,
  "estimated_completion": "2025-10-05T16:00:00Z"
}
```

### Process State Inspection

```bash
python run_sdlc.py --list
```

Output:
```
Found 3 saved processes:

Process ID: 001
  Phase: implementation_complete
  Created: 2025-10-05T14:00:00Z
  Updated: 2025-10-05T15:30:00Z
  Errors: 0
  Artifacts: 5

Process ID: 002
  Phase: test_execution
  Created: 2025-10-05T15:00:00Z
  Updated: 2025-10-05T15:45:00Z
  Errors: 0
  Artifacts: 7
```

### Metrics Dashboard

View performance metrics:

```bash
cat logs/{ISSUE_NUMBER}/metrics.json | jq '.'
```

Sample metrics:
```json
{
  "process_id": "001",
  "total_duration_seconds": 3600,
  "phase_durations": {
    "prd_generation": 300,
    "task_planning": 180,
    "implementation": 1800,
    "code_review": 240,
    "test_creation": 420,
    "test_execution": 600,
    "validation": 60
  },
  "agent_activity": {
    "Tanya": 1,
    "Cowboy": 3,
    "Colin": 2,
    "Terry": 1,
    "Tony": 1
  },
  "api_calls": 147,
  "context_summarizations": 0,
  "code_review_iterations": 1
}
```

### Notification Alerts

Configure notifications in `config/config.yaml`:

```yaml
notifications:
  enabled: true
  channels:
    - file      # Status files
    - webhook   # HTTP webhook
  webhook_url: "https://your-webhook-url.com"
```

You'll receive notifications for:
- Process started
- Phase transitions (optional)
- Process completed
- Process failed

---

## Understanding Results

After completion, review these artifacts to understand what was accomplished.

### Completion Report

Location: `issues/issue-{NUMBER}-{TITLE}/completion-report.md`

The completion report is your primary deliverable. It contains:

1. **Requirements Summary** - What was requested
2. **Generated Artifacts** - Links to all documents
3. **Success Criteria Validation** - Each criterion with screenshot proof
4. **SDLC Execution Summary** - How long each phase took
5. **Final Approval** - Engineering Manager sign-off

Example:
```markdown
# Completion Report: Issue #001 - Add User Login Feature

## Requirements Summary
Implement a basic user login system with email and password authentication.

## Generated Artifacts
- PRD: /issues/issue-001-add-user-login-feature/PRD.md
- Engineering Tasks: /issues/issue-001-add-user-login-feature/engineering-tasks.md
- Code Review: /issues/issue-001-add-user-login-feature/code-review.md
- Test Cases: /issues/issue-001-add-user-login-feature/test-cases.md
- Test Results: /issues/issue-001-add-user-login-feature/test-results.md

## Success Criteria Validation

### ✅ Criterion 1: Login form accepts email and password
**Status:** Validated
**Screenshot:** screenshots/001/success-criterion-1-login-form-fields.png
**Validation:** Form renders with email and password input fields, both functioning correctly.

### ✅ Criterion 2: Valid credentials authenticate successfully
**Status:** Validated
**Screenshot:** screenshots/001/success-criterion-2-successful-login.png
**Validation:** User with test credentials successfully authenticated and redirected to dashboard.

### ✅ Criterion 3: Invalid credentials show error message
**Status:** Validated
**Screenshot:** screenshots/001/success-criterion-3-error-message.png
**Validation:** Error message displays when incorrect credentials entered.

### ✅ Criterion 4: User session persists after login
**Status:** Validated
**Screenshot:** screenshots/001/success-criterion-4-session-persistence.png
**Validation:** User remains authenticated after page reload.

## SDLC Execution Summary
- **Total Duration:** 1 hour 15 minutes
- **Phases Completed:** 8
- **Agents Involved:** Tanya, Cowboy, Colin, Terry, Tony
- **Code Review Iterations:** 1
- **Tests Created:** 12
- **Tests Passed:** 12
- **Build Status:** Success

## Final Approval
All success criteria validated with screenshot evidence.
Code review approved with no critical issues.
All tests passing.

**Status:** ✅ APPROVED FOR MERGE

**Approved By:** Engineering Manager (Claude)
**Timestamp:** 2025-10-05T15:45:00Z
```

### Screenshot Evidence

Location: `screenshots/{ISSUE_NUMBER}/`

Screenshots provide visual proof that success criteria were met:

```
screenshots/001/
├── success-criterion-1-login-form-fields.png
├── success-criterion-2-successful-login.png
├── success-criterion-3-error-message.png
└── success-criterion-4-session-persistence.png
```

Each screenshot has accompanying metadata:

```json
{
  "timestamp": "2025-10-05T15:30:00Z",
  "success_criterion": "Login form accepts email and password",
  "test_case_id": "TC-001",
  "result": "pass",
  "screenshot_path": "screenshots/001/success-criterion-1-login-form-fields.png"
}
```

### Code Changes

Code changes are committed to a feature branch:

```bash
# View the feature branch
git log feature/001-add-user-login-feature

# See what changed
git diff main..feature/001-add-user-login-feature

# Review commit history
git log --oneline feature/001-add-user-login-feature
```

Commits follow the template: `[001] Description of change`

### Test Results

Location: `issues/issue-{NUMBER}-{TITLE}/test-results.md`

Detailed test execution results:

```markdown
# Test Results: Issue #001

## Summary
- **Total Tests:** 12
- **Passed:** 12
- **Failed:** 0
- **Skipped:** 0
- **Coverage:** 87%

## Test Cases

### TC-001: Login with valid credentials
**Status:** ✅ PASS
**Duration:** 2.3s
**Screenshot:** screenshots/001/test-tc-001.png

### TC-002: Login with invalid email
**Status:** ✅ PASS
**Duration:** 1.8s
**Screenshot:** screenshots/001/test-tc-002.png

[... more test cases ...]

## Coverage Report
- src/auth/login.ts: 92%
- src/auth/session.ts: 84%
- src/components/LoginForm.tsx: 88%
```

---

## Advanced Features

### Process Recovery

If a process fails or is interrupted, you can recover and resume:

```bash
# Recover a failed process
python run_sdlc.py --recover 001
```

The framework will:
1. Load the saved process state
2. Validate previously completed phases
3. Resume from the last successful checkpoint
4. Continue to completion

### Parallel Processing

Run multiple SDLC processes concurrently:

```python
import asyncio
from run_sdlc import SDLCFramework

async def parallel_processes():
    framework = SDLCFramework()

    # Run multiple processes in parallel
    results = await asyncio.gather(
        framework.run_from_issue_number("001"),
        framework.run_from_issue_number("002"),
        framework.run_from_issue_number("003"),
        return_exceptions=True
    )

    for i, result in enumerate(results, 1):
        if isinstance(result, Exception):
            print(f"Process {i} failed: {result}")
        elif result:
            print(f"Process {i} succeeded")
        else:
            print(f"Process {i} failed")

asyncio.run(parallel_processes())
```

Configure concurrent process limit in `config/config.yaml`:

```yaml
framework:
  max_concurrent_processes: 10
```

### Custom Agents

Add specialized agents for specific tasks:

1. **Create agent definition:**

```markdown
# /Users/shanespeering/.claude/agents/DatabaseExpert.md

Name: DatabaseExpert
Description: Specializes in database schema design and optimization

## Capabilities
- Design normalized database schemas
- Write optimized SQL queries
- Create database migrations
- Performance tuning

## Tools
- SQL linters
- Schema validators
- Query analyzers
```

2. **Map to role:**

```yaml
# config/agents_mapping.yaml
specialized_agents:
  database_expert:
    agent_name: "DatabaseExpert"
    description: "Database schema and query optimization"
```

3. **Use in tasks:**

The Lead Developer can now assign database-related tasks to DatabaseExpert.

### Custom SDLC Phases

Extend the SDLC with custom phases:

```yaml
# config/config.yaml
sdlc_phases:
  - name: "requirements_processing"
    timeout_minutes: 10
  - name: "prd_generation"
    timeout_minutes: 60
  - name: "security_review"        # Custom phase
    timeout_minutes: 30
  - name: "task_planning"
    timeout_minutes: 30
  # ... rest of phases
```

### Webhooks Integration

Integrate with external systems via webhooks:

```yaml
# config/config.yaml
notifications:
  enabled: true
  webhook_url: "https://your-system.com/sdlc-webhook"
```

Webhook payload:
```json
{
  "event_type": "process_completed",
  "process_id": "001",
  "issue_title": "Add User Login Feature",
  "status": "success",
  "completion_report_path": "/issues/issue-001-add-user-login-feature/completion-report.md",
  "duration_seconds": 4500,
  "timestamp": "2025-10-05T15:45:00Z"
}
```

### Git Pull Request Creation

Automatically create pull requests:

```yaml
# config/config.yaml
pull_request:
  enabled: true
  default_reviewers:
    - "tech-lead"
    - "senior-dev"
  labels:
    - "automated-sdlc"
    - "needs-review"
```

The framework will:
1. Create PR with generated description
2. Link to original issue
3. Include test results and screenshots
4. Assign reviewers
5. Apply labels

---

## Best Practices

### Requirements Writing

**1. Write Clear Success Criteria**

Each criterion should be:
- Specific and measurable
- Independently testable
- Observable (can be captured in screenshot)
- Binary (pass/fail, not subjective)

**2. Provide Context**

Explain the "why" behind requirements:
- User pain points
- Business value
- Technical constraints
- Integration points

**3. Include Examples**

Show examples of:
- Expected behavior
- Edge cases
- Error conditions
- Sample data

### Process Management

**1. Use Descriptive Titles**

❌ Bad: "Fix bug"
✅ Good: "Fix pagination reset on search results page 2+"

**2. Monitor First Run**

Watch the logs for your first few processes to understand the flow.

**3. Review Completion Reports**

Always review completion reports before merging code.

**4. Validate Screenshots**

Manually verify that screenshots actually demonstrate success criteria.

### Configuration

**1. Tune Timeouts**

Adjust phase timeouts based on your project complexity:

```yaml
sdlc_phases:
  - name: "implementation"
    timeout_minutes: 480  # Increase for complex features
```

**2. Configure Rate Limits**

Stay within Anthropic API limits:

```yaml
rate_limiting:
  requests_per_minute: 50
  requests_per_hour: 3000
```

**3. Set Appropriate Log Levels**

Development:
```yaml
logging:
  level: "DEBUG"
```

Production:
```yaml
logging:
  level: "INFO"
```

### Code Quality

**1. Review Code Changes**

Even though automated, review the code:
```bash
git diff main..feature/001-add-user-login-feature
```

**2. Run Additional Tests**

Supplement automated tests with manual testing:
```bash
npm test
npm run e2e
```

**3. Check Code Review Feedback**

Read the code review document:
```bash
cat issues/issue-001-add-user-login-feature/code-review.md
```

### Security

**1. Never Commit Secrets**

The Code Reviewer will flag hardcoded secrets, but double-check:
```bash
git diff main..feature/001-* | grep -i "api_key\|password\|secret"
```

**2. Review Security Findings**

Pay special attention to Critical security issues in code review.

**3. Validate Input Handling**

Check that user input is properly validated and sanitized.

---

## Common Use Cases

### Use Case 1: Feature Development

**Scenario:** Add a new feature to your application

**Steps:**

1. Write requirements file:
```bash
cat > requirements/101.txt << 'EOF'
Title: Add Export to CSV Feature

## Description
Users need to export data tables to CSV for offline analysis.

## Requirements
- Export button on data tables
- Generates CSV with all visible columns
- Downloads with meaningful filename
- Handles large datasets (10,000+ rows)

## Success Criteria
- Export button visible on data tables
- Clicking export downloads CSV file
- CSV contains all table data
- Filename includes table name and timestamp
EOF
```

2. Run framework:
```bash
python run_sdlc.py --issue 101
```

3. Monitor progress:
```bash
tail -f logs/101/process.log
```

4. Review completion report:
```bash
cat issues/issue-101-add-export-to-csv-feature/completion-report.md
```

5. Merge feature branch:
```bash
git merge feature/101-add-export-to-csv-feature
```

### Use Case 2: Bug Fix

**Scenario:** Fix a reported bug

**Steps:**

1. Create requirements from bug report:
```markdown
Title: Fix Date Picker Not Showing Future Dates

## Description
Date picker component currently only shows dates up to today.
Users cannot select future dates for scheduling features.

## Requirements
- Date picker shows all future dates
- Maintains existing behavior for past dates
- Works on all browsers
- Mobile-friendly touch interaction

## Success Criteria
- Date picker calendar shows next month
- User can select date 30 days in future
- Selected future date displays correctly
- Works on mobile Safari and Chrome
```

2. Run as normal process
3. Code Reviewer will analyze root cause
4. Developer implements fix
5. Tester creates regression tests
6. QA validates the fix works

### Use Case 3: Refactoring

**Scenario:** Refactor code without changing behavior

**Steps:**

1. Write requirements for refactoring:
```markdown
Title: Refactor Authentication Module

## Description
Current auth code is monolithic and hard to test.
Refactor into smaller, testable modules.

## Requirements
- Split auth logic into separate modules
- Maintain 100% backward compatibility
- Improve test coverage to 90%+
- Add comprehensive documentation

## Success Criteria
- All existing tests still pass
- New unit tests for each module
- Code coverage increased to 90%+
- JSDoc comments on all public functions
- No change in API behavior
```

2. Developer refactors while maintaining tests
3. Code Reviewer validates no breaking changes
4. QA confirms all original functionality works

### Use Case 4: Documentation

**Scenario:** Generate documentation for existing code

**Steps:**

1. Requirements for documentation:
```markdown
Title: Document API Endpoints

## Description
API endpoints need comprehensive documentation for
external developers integrating with our system.

## Requirements
- Document all public API endpoints
- Include request/response examples
- Specify authentication requirements
- List error codes and meanings

## Success Criteria
- OpenAPI/Swagger spec generated
- Each endpoint has description and example
- Authentication flow documented
- Error codes documented with examples
```

2. Framework generates documentation
3. Tech writer can review and enhance

### Use Case 5: Testing Enhancement

**Scenario:** Add tests to under-tested code

**Steps:**

1. Requirements for test coverage:
```markdown
Title: Add Tests for Payment Processing Module

## Description
Payment module has only 40% test coverage.
Need comprehensive tests for reliability.

## Requirements
- Unit tests for all payment functions
- Integration tests for payment flows
- Mock external payment gateway
- Test error conditions and edge cases

## Success Criteria
- Test coverage reaches 90%+
- All payment paths tested
- Error handling tested
- Edge cases covered
```

2. Tester creates comprehensive test suite
3. QA validates tests catch known issues

---

## Next Steps

Now that you understand the basics:

1. **Read Architecture Documentation** - Understand how the framework works internally
   - See `documentation/ARCHITECTURE.md`

2. **Review API Reference** - Learn programmatic usage
   - See `documentation/API_REFERENCE.md`

3. **Study Configuration Options** - Customize for your needs
   - See `documentation/CONFIGURATION.md`

4. **Troubleshooting Guide** - Solve common issues
   - See `documentation/TROUBLESHOOTING.md`

5. **Try a Sample Project** - Run your first process

---

## Getting Help

### Check Logs First

```bash
# Process log
cat logs/{ISSUE_NUMBER}/process.log

# Error log
cat logs/{ISSUE_NUMBER}/errors.log

# Agent-specific log
cat logs/{ISSUE_NUMBER}/{AGENT_NAME}.log
```

### Review Documentation

- `documentation/TROUBLESHOOTING.md` - Common issues and solutions
- `documentation/ARCHITECTURE.md` - System design
- `documentation/API_REFERENCE.md` - Programmatic usage
- `documentation/CONFIGURATION.md` - All configuration options

### Inspect Process State

```bash
# List all processes
python run_sdlc.py --list

# Check process state
cat context_storage/process_states/{ISSUE_NUMBER}.json
```

### Community Resources

- GitHub Issues: Report bugs and request features
- Internal Wiki: Team-specific customizations
- Slack Channel: Real-time help from team

---

**Last Updated:** 2025-10-05
**Version:** 1.0.0
**Maintainer:** Dev Team 1a
