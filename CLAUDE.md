# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an **Autonomous SDLC Agent Framework** built with the Anthropic Agent SDK. The framework orchestrates a complete Software Development Lifecycle from requirements to verified working code using specialized AI agents.

**Project Directory**: `/Users/shanespeering/Dev/dev team 1`
**Agent Definitions**: `/Users/shanespeering/.claude/agents`
**Framework Reference**: https://www.anthropic.com/engineering/building-agents-with-the-claude-agent-sdk

## Core Architecture

### Agent Team Structure
The framework uses specialized agents mapped to SDLC roles:

- **Engineering Manager** - Orchestrates SDLC, validates completion
- **Product Specialist (Tanya)** - Writes PRDs from requirements
- **Lead Developer (Cowboy)** - Creates and assigns engineering tasks
- **Developer** - Implements code changes
- **Code Reviewer (Colin)** - Reviews code quality and security
- **Tester (Terry)** - Writes test cases
- **QA Tester (Tony)** - Executes tests and validates

### Workflow Trigger
The system activates when a requirements file is placed in:
```
/requirements/{GITHUB_ISSUE_NUMBER}.txt
```

### SDLC Process Flow
1. **Requirements Analysis** - Product Specialist creates PRD from requirements file
2. **Planning** - Lead Developer breaks PRD into engineering tasks
3. **Development** - Developer implements tasks and commits code
4. **Code Review** - Code Reviewer examines changes and approves/rejects
5. **Testing** - Tester creates test cases, QA executes and captures screenshots
6. **Validation** - Engineering Manager verifies screenshots match success criteria

## Key Implementation Principles

### Context Management
- Each agent maintains its own context (don't dump everything into Engineering Manager)
- Use Anthropic's Context Management tools for persistence and summarization
- Context is loaded as needed per agent

### Verification Requirements
**CRITICAL**: Engineering Manager MUST verify screenshot evidence of success criteria before declaring work complete. Never report completion without:
1. Screenshots of working features
2. All tests passing
3. All SDLC steps completed
4. Success criteria validated

### Error Handling
- Document all failures
- Implement feedback loops for corrective action
- Log all decisions and actions
- Never report completion if validation fails

## Directory Structure

```
/requirements/     - Requirements files trigger SDLC
/logs/             - Process execution logs
/documentation/    - SDLC docs and decision logs
/tests/            - Test artifacts
/screenshots/      - Success criteria verification screenshots
```

## Core Framework Files

- `sdlc_manager.py` - Engineering Manager orchestrator
- `agent_loader.py` - Loads agents from ~/.claude/agents
- `context_manager.py` - Intelligent context management
- `requirements_processor.py` - Processes requirement files
- `run_sdlc.py` - Entry point to trigger SDLC
- `config.yaml` - Framework configuration
- `agents_mapping.yaml` - Maps agents to SDLC roles

## Development Commands

### Running the Framework
```bash
python run_sdlc.py
```

### Testing
```bash
# Run all tests
pytest

# Run specific test
pytest tests/test_sdlc_manager.py
```

### Logging
All agent actions are logged to `/logs/` with timestamps and context.

## Git Workflow

- Create feature branches for work
- Use meaningful commit messages following the pattern: `{agent_role}: {action} - {description}`
- Engineering Manager handles merge operations after validation

## Documentation Standards

Follow the pattern in existing `claude.md`:
- `/documentation/architecture.md` - System design decisions
- `/documentation/sdlc_process.md` - Process flow documentation
- `/documentation/decisions/` - Decision logs with timestamps
- `/documentation/test_results.md` - Test execution results

## Critical Rules

1. **Autonomous Operation** - Framework must run end-to-end without human intervention once triggered
2. **No Premature Completion** - Never report done until ALL success criteria are verified with screenshots
3. **Context Intelligence** - Use proper context management; don't overload single agent
4. **Production Ready** - Build for production, not prototype quality
5. **Observable** - Log everything for debugging and audit trails

## Agent Communication Protocol

Agents communicate via structured messages containing:
- `agent_id` - Sender identification
- `task_id` - Current task reference
- `status` - Current state (in_progress, completed, blocked, failed)
- `artifacts` - Code, documentation, screenshots produced
- `next_agent` - Handoff target

## Success Criteria for Framework Completion

The framework is complete ONLY when:
1. Requirements file triggers full autonomous SDLC
2. Code is written, reviewed, and tested automatically
3. Screenshots verify all success criteria
4. Engineering Manager confirms completion with evidence
5. Full end-to-end demonstration works
6. All documentation is complete and updated
