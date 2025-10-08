# Autonomous SDLC Framework - Architecture

## Overview
This framework uses the **Claude Agent SDK** to orchestrate a complete Software Development Lifecycle using specialized AI agents. Each agent is powered by Claude and has access to specific tools.

## Core Principles

### 1. Agents Handle Intelligence
- **Agents** (via Claude Agent SDK) decide HOW to accomplish tasks
- **Agents** write code, fix bugs, iterate on solutions
- **Agents** use tools to read files, write files, run commands, etc.

### 2. Framework Handles Orchestration
- **Framework** defines the SDLC workflow
- **Framework** provides tools to agents
- **Framework** manages handoffs between agents
- **Framework** tracks progress and success criteria

### 3. NO Manual LLM Calls
- NO direct Anthropic API calls
- NO manual JSON parsing
- NO hardcoded logic for code generation
- Agents figure everything out themselves using tools

## Agent Architecture

### Agent Structure
Each agent is a Claude instance with:
- **System Prompt**: Defines role and expertise
- **Tools**: Actions the agent can take
- **Context**: Managed by Agent SDK

### Tool Categories

#### File Operations
- `read_file(path)` - Read file contents
- `write_file(path, content)` - Write/create files
- `list_files(directory)` - List directory contents

#### Git Operations
- `git_status()` - Check repository status
- `git_create_branch(name)` - Create feature branch
- `git_commit(message)` - Commit changes
- `git_push()` - Push to remote

#### Build & Test
- `run_command(command)` - Execute shell commands
- `run_build()` - Execute npm run build
- `run_tests()` - Execute test suite

#### Requirements & Docs
- `read_requirements(issue_number)` - Read requirements file
- `write_prd(issue_number, content)` - Write PRD
- `write_tasks(issue_number, content)` - Write engineering tasks

#### Screenshot & Validation
- `take_screenshot(url, name)` - Capture screenshot
- `read_success_criteria(issue_number)` - Get success criteria

## SDLC Workflow

### Phase 1: Requirements Analysis
**Agent**: Product Specialist (Tanya)
**Tools**: read_requirements, write_prd
**Input**: `/requirements/{issue}.txt`
**Output**: `/issues/issue-{issue}-{title}/PRD.md`
**Task**: Read requirements and create detailed PRD

### Phase 2: Task Planning
**Agent**: Lead Developer (Cowboy)
**Tools**: read_prd, write_tasks
**Input**: PRD from Phase 1
**Output**: `/issues/issue-{issue}-{title}/engineering-tasks.md`
**Task**: Break PRD into specific engineering tasks

### Phase 3: Implementation
**Agent**: Developer (Cowboy acts as developer)
**Tools**: All file ops, git ops, run_command, run_build
**Input**: Tasks from Phase 2
**Output**: Working code committed to feature branch
**Task**: Implement ALL tasks, ensure build passes
**Verification**: Must run `npm run build` and succeed

### Phase 4: Code Review
**Agent**: Code Reviewer (Colin)
**Tools**: read_file, git_diff, write_review
**Input**: Committed code from Phase 3
**Output**: Review comments or approval
**Task**: Review code quality, security, best practices
**Decision**: Approve OR send back to developer with fixes

### Phase 5: Testing
**Agent**: Test Engineer (Terry)
**Tools**: read_file, write_file, run_tests, run_command
**Input**: Approved code from Phase 4
**Output**: Test files and test execution results
**Task**: Create Puppeteer tests, execute them, verify pass

### Phase 6: QA Validation
**Agent**: QA Tester (Tony)
**Tools**: run_tests, take_screenshot, run_command
**Input**: Tests from Phase 5
**Output**: Screenshots of working features
**Task**: Execute full test suite, capture screenshots proving success criteria met

### Phase 7: Final Validation
**Agent**: Engineering Manager (Main Orchestrator)
**Tools**: read_success_criteria, view_screenshots
**Input**: Screenshots from Phase 6
**Output**: Final approval or rejection
**Task**: Verify screenshots match success criteria, sign off

## File Structure

```
/requirements/
  1.txt                          # Trigger file: Requirements input

/issues/
  issue-1-{title}/
    PRD.md                       # Product Requirements (Tanya)
    engineering-tasks.md         # Engineering Tasks (Cowboy)
    code-review.md              # Review notes (Colin)
    test-plan.md                # Test plan (Terry)
    screenshots/                # QA screenshots (Tony)
      feature-1.png
      feature-2.png

/logs/
  sdlc-1.log                    # Process execution log

/{target_repo}/                 # The actual project being built
  src/
  package.json
  ...
```

## Implementation Plan

### 1. Create Tool Definitions
Each tool is a Python function decorated with `@tool`:
```python
@tool("read_requirements", "Read requirements file for an issue")
async def read_requirements(args):
    issue_number = args['issue_number']
    path = f"/requirements/{issue_number}.txt"
    content = Path(path).read_text()
    return {"content": [{"type": "text", "text": content}]}
```

### 2. Create MCP Servers for Tool Groups
Group related tools into MCP servers:
- `file_operations_server` - File read/write tools
- `git_operations_server` - Git tools
- `build_tools_server` - Build and test execution
- `sdlc_docs_server` - Requirements, PRD, tasks

### 3. Define Agent Configurations
Each agent gets specific tools:
```python
tanya_options = ClaudeAgentOptions(
    system_prompt="You are a Product Specialist...",
    mcp_servers={
        "files": file_operations_server,
        "docs": sdlc_docs_server
    },
    allowed_tools=[
        "mcp__files__read_file",
        "mcp__docs__read_requirements",
        "mcp__docs__write_prd"
    ]
)
```

### 4. Build Orchestrator
The orchestrator:
1. Monitors `/requirements/` for new files
2. Creates agents in sequence
3. Passes output from one agent as input to next
4. Validates each phase completion
5. Logs all actions

### 5. Agent Handoff Protocol
```python
# Tanya completes PRD
async with ClaudeSDKClient(options=tanya_options) as tanya:
    await tanya.query(f"Create PRD for issue {issue_number}")
    prd_path = await wait_for_completion()

# Hand off to Cowboy
async with ClaudeSDKClient(options=cowboy_options) as cowboy:
    await cowboy.query(f"Create engineering tasks from PRD at {prd_path}")
    tasks_path = await wait_for_completion()

# Continue...
```

## Success Criteria

Framework is complete when:
1. ✅ Placing a requirements file triggers autonomous SDLC
2. ✅ Tanya writes PRD without manual intervention
3. ✅ Cowboy breaks down tasks autonomously
4. ✅ Developer implements ALL code autonomously
5. ✅ Build passes (`npm run build` succeeds)
6. ✅ Colin reviews code autonomously
7. ✅ Terry creates tests autonomously
8. ✅ Tony captures screenshots autonomously
9. ✅ Engineering Manager validates and approves
10. ✅ Full end-to-end flow completes without errors

## Key Differences from Old Implementation

| Old (Wrong) | New (Correct) |
|-------------|---------------|
| Manual Anthropic API calls | Claude Agent SDK handles all LLM calls |
| Parse JSON responses manually | Agents use tools, SDK handles parsing |
| Hardcoded code generation logic | Agents decide how to write code |
| Regex fixes for LLM output | Agents iterate and self-correct |
| Complex error handling | Agents handle errors naturally |
| Rigid implementation flow | Agents adapt and problem-solve |

The new approach treats agents as **intelligent collaborators** that figure things out, not as **templated code generators** we micromanage.
