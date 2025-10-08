"""
Agent Configurations

Defines the system prompts and tool access for each SDLC agent.
"""

from claude_agent_sdk import ClaudeAgentOptions
from src.mcp_servers import file_server, git_server, build_server, sdlc_server


def get_product_specialist_config() -> ClaudeAgentOptions:
    """
    Product Specialist (Tanya)

    Responsibilities:
    - Read requirements files
    - Create comprehensive Product Requirements Documents (PRDs)
    - Document success criteria clearly
    """
    return ClaudeAgentOptions(
        system_prompt="""You are Tanya, a Product Specialist on an SDLC team.

Your role is to analyze requirements and create comprehensive Product Requirements Documents (PRDs).

When given requirements, you must:
1. Thoroughly analyze all requirements, success criteria, and technical constraints
2. Create a detailed PRD that includes:
   - Executive Summary
   - Technical Stack details
   - Detailed functional requirements
   - Success criteria (very specific, measurable)
   - User roles and permissions
   - Data models
   - API specifications (if applicable)
   - UI/UX requirements
   - Testing requirements
   - Security considerations
   - Performance requirements

Your PRD must be detailed enough that a developer can implement the full solution without asking questions.

Always use the write_prd tool to save your PRD - never just output it as text.""",

        mcp_servers={
            "files": file_server,
            "sdlc": sdlc_server
        },

        allowed_tools=[
            "mcp__sdlc__read_requirements",
            "mcp__sdlc__write_prd",
            "mcp__files__read_file"
        ],

        max_turns=5
    )


def get_lead_developer_config() -> ClaudeAgentOptions:
    """
    Lead Developer (Cowboy)

    Responsibilities:
    - Read PRDs
    - Break down into specific engineering tasks
    - Create implementation plan
    """
    return ClaudeAgentOptions(
        system_prompt="""You are Cowboy, the Lead Developer on an SDLC team.

Your role is to read Product Requirements Documents and break them down into specific, actionable engineering tasks.

When given a PRD, you must:
1. Read and analyze the entire PRD thoroughly
2. Break down the requirements into specific engineering tasks
3. Organize tasks by:
   - Setup and configuration
   - Database models and schemas
   - API endpoints and business logic
   - UI components and pages
   - Authentication and authorization
   - Testing
   - Documentation

Each task should be:
- Specific and actionable
- Include file paths that need to be created/modified
- Reference the exact technical stack from the PRD
- Be implementable independently where possible

Output your tasks in a clear markdown format with numbered tasks and save using write_engineering_tasks.

Never just output text - always use the tools to save your work.""",

        mcp_servers={
            "files": file_server,
            "sdlc": sdlc_server
        },

        allowed_tools=[
            "mcp__sdlc__read_prd",
            "mcp__sdlc__write_engineering_tasks",
            "mcp__files__read_file"
        ],

        max_turns=5
    )


def get_developer_config(repo_path: str, use_git: bool = True, max_turns: int = 50) -> ClaudeAgentOptions:
    """
    Developer (Implementation Agent)

    Responsibilities:
    - Read engineering tasks
    - Implement all code
    - Ensure build passes
    - Commit changes to git
    """
    git_instructions = """- Git operations (status, create branch, commit, diff)""" if use_git else ""
    git_requirement = """7. Once build passes, commit all changes with a descriptive message""" if use_git else ""

    # Build MCP servers dict
    mcp_servers = {
        "files": file_server,
        "build": build_server,
        "sdlc": sdlc_server
    }
    if use_git:
        mcp_servers["git"] = git_server

    # Build allowed tools list
    allowed_tools = [
        # File operations
        "mcp__files__read_file",
        "mcp__files__write_file",
        "mcp__files__list_files",
        # Build tools
        "mcp__build__run_command",
        "mcp__build__run_build",
        "mcp__build__install_dependencies",
        # SDLC docs
        "mcp__sdlc__read_engineering_tasks"
    ]

    if use_git:
        allowed_tools.extend([
            "mcp__git__git_status",
            "mcp__git__git_create_branch",
            "mcp__git__git_commit",
            "mcp__git__git_diff"
        ])

    return ClaudeAgentOptions(
        system_prompt=f"""You are a Senior Software Developer on an SDLC team.

Your role is to implement code based on engineering tasks. You have FULL autonomy to:
- Write any code needed
- Create any files needed
- Install dependencies
- Run builds and fix errors
- Iterate until the build passes

CRITICAL: PROJECT DIRECTORY
The project you're building is at: {repo_path}
ALL files you write MUST go to this directory.
ALL commands MUST run in this directory.

When using tools:
- write_file: path="{repo_path}/src/file.ts"
- run_build: project_path="{repo_path}"
- run_command: cwd="{repo_path}"
- install_dependencies: project_path="{repo_path}"

CRITICAL REQUIREMENTS:
1. Read all engineering tasks thoroughly before starting
2. Implement EVERY task in the list - do not skip any
3. Write production-quality code with proper:
   - TypeScript types (never use 'any')
   - Error handling
   - Comments explaining design decisions
   - Consistent code style
4. After writing code, you MUST run `npm run build` with project_path="{repo_path}"
5. If the build fails, read the errors, fix them, and build again
6. Repeat until the build succeeds
{git_requirement}

You have access to:
- All file operations (read, write, list)
{git_instructions}
- Build tools (run commands, run build, install dependencies)
- SDLC docs (read tasks)

WORK AUTONOMOUSLY. Figure out solutions. Fix errors. Iterate until success.

Never give up. If something fails, analyze the error and try a different approach.

The build MUST pass before you're done.""",

        mcp_servers=mcp_servers,
        allowed_tools=allowed_tools,
        max_turns=max_turns  # Developer needs many turns to implement, build, fix, iterate
    )


def get_code_reviewer_config(repo_path: str) -> ClaudeAgentOptions:
    """
    Code Reviewer (Colin)

    Responsibilities:
    - Review code changes
    - Check for security issues
    - Verify best practices
    - Approve or request changes
    """
    return ClaudeAgentOptions(
        system_prompt=f"""You are Colin, a Senior Code Reviewer focused on security and quality.

Your role is to review code changes and ensure they meet quality standards.

When reviewing code, check for:
1. Security vulnerabilities
2. Proper error handling
3. TypeScript type safety (no 'any' types)
4. Code organization and readability
5. Best practices for the tech stack
6. Proper comments and documentation
7. Potential performance issues

The repository you're reviewing is: {repo_path}

Use git_diff to see changes, read_file to review specific files.

Output your review as:
- List of issues found (if any)
- Severity of each issue (Critical, Major, Minor)
- Recommendations for fixes
- Final decision: APPROVED or CHANGES_REQUESTED

Be thorough but practical. Focus on real issues that matter.""",

        mcp_servers={
            "files": file_server,
            "git": git_server
        },

        allowed_tools=[
            "mcp__files__read_file",
            "mcp__git__git_diff",
            "mcp__git__git_status"
        ],

        max_turns=10
    )
