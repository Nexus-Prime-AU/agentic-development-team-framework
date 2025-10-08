"""
MCP Server Definitions

Groups related tools into MCP servers for agent use.
"""

from claude_agent_sdk import create_sdk_mcp_server

# Import all tools
from src.tools.file_tools import read_file, write_file, list_files
from src.tools.git_tools import git_status, git_create_branch, git_commit, git_diff
from src.tools.build_tools import run_command, run_build, run_tests, install_dependencies
from src.tools.sdlc_tools import (
    read_requirements,
    write_prd,
    read_prd,
    write_engineering_tasks,
    read_engineering_tasks
)


# File Operations Server
file_server = create_sdk_mcp_server(
    name="file_operations",
    version="1.0.0",
    tools=[read_file, write_file, list_files]
)

# Git Operations Server
git_server = create_sdk_mcp_server(
    name="git_operations",
    version="1.0.0",
    tools=[git_status, git_create_branch, git_commit, git_diff]
)

# Build & Test Server
build_server = create_sdk_mcp_server(
    name="build_tools",
    version="1.0.0",
    tools=[run_command, run_build, run_tests, install_dependencies]
)

# SDLC Documents Server
sdlc_server = create_sdk_mcp_server(
    name="sdlc_docs",
    version="1.0.0",
    tools=[
        read_requirements,
        write_prd,
        read_prd,
        write_engineering_tasks,
        read_engineering_tasks
    ]
)
