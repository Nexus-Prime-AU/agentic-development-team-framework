"""
Git Operation Tools for SDLC Agents

These tools allow agents to perform git operations.
"""

import subprocess
from pathlib import Path
from typing import Dict, Any
from claude_agent_sdk import tool


def run_git_command(repo_path: str, command: list) -> tuple[str, str, int]:
    """Helper to run git commands"""
    result = subprocess.run(
        ['git'] + command,
        cwd=repo_path,
        capture_output=True,
        text=True
    )
    return result.stdout, result.stderr, result.returncode


@tool(
    name="git_status",
    description="Get the current status of the git repository",
    input_schema={
        "type": "object",
        "properties": {
            "repo_path": {
                "type": "string",
                "description": "Absolute path to the git repository"
            }
        },
        "required": ["repo_path"]
    }
)
async def git_status(args: Dict[str, Any]) -> Dict[str, Any]:
    """Get git status"""
    try:
        stdout, stderr, code = run_git_command(args['repo_path'], ['status', '--short'])

        if code != 0:
            return {
                "content": [{
                    "type": "text",
                    "text": f"Git error: {stderr}"
                }],
                "isError": True
            }

        return {
            "content": [{
                "type": "text",
                "text": f"Git status:\n{stdout if stdout else 'Working tree clean'}"
            }]
        }
    except Exception as e:
        return {
            "content": [{
                "type": "text",
                "text": f"Error running git status: {str(e)}"
            }],
            "isError": True
        }


@tool(
    name="git_create_branch",
    description="Create and checkout a new git branch",
    input_schema={
        "type": "object",
        "properties": {
            "repo_path": {
                "type": "string",
                "description": "Absolute path to the git repository"
            },
            "branch_name": {
                "type": "string",
                "description": "Name of the branch to create"
            }
        },
        "required": ["repo_path", "branch_name"]
    }
)
async def git_create_branch(args: Dict[str, Any]) -> Dict[str, Any]:
    """Create and checkout a new branch"""
    try:
        stdout, stderr, code = run_git_command(
            args['repo_path'],
            ['checkout', '-b', args['branch_name']]
        )

        if code != 0:
            return {
                "content": [{
                    "type": "text",
                    "text": f"Git error: {stderr}"
                }],
                "isError": True
            }

        return {
            "content": [{
                "type": "text",
                "text": f"Created and checked out branch: {args['branch_name']}"
            }]
        }
    except Exception as e:
        return {
            "content": [{
                "type": "text",
                "text": f"Error creating branch: {str(e)}"
            }],
            "isError": True
        }


@tool(
    name="git_commit",
    description="Stage all changes and commit with a message",
    input_schema={
        "type": "object",
        "properties": {
            "repo_path": {
                "type": "string",
                "description": "Absolute path to the git repository"
            },
            "message": {
                "type": "string",
                "description": "Commit message"
            }
        },
        "required": ["repo_path", "message"]
    }
)
async def git_commit(args: Dict[str, Any]) -> Dict[str, Any]:
    """Stage all changes and create a commit"""
    try:
        # Stage all changes
        stdout, stderr, code = run_git_command(args['repo_path'], ['add', '-A'])

        if code != 0:
            return {
                "content": [{
                    "type": "text",
                    "text": f"Git add error: {stderr}"
                }],
                "isError": True
            }

        # Commit
        stdout, stderr, code = run_git_command(
            args['repo_path'],
            ['commit', '-m', args['message']]
        )

        if code != 0:
            # Check if there's nothing to commit
            if 'nothing to commit' in stdout or 'nothing to commit' in stderr:
                return {
                    "content": [{
                        "type": "text",
                        "text": "No changes to commit"
                    }]
                }
            return {
                "content": [{
                    "type": "text",
                    "text": f"Git commit error: {stderr}"
                }],
                "isError": True
            }

        return {
            "content": [{
                "type": "text",
                "text": f"Successfully committed changes:\n{stdout}"
            }]
        }
    except Exception as e:
        return {
            "content": [{
                "type": "text",
                "text": f"Error committing: {str(e)}"
            }],
            "isError": True
        }


@tool(
    name="git_diff",
    description="Show diff of changes in the repository",
    input_schema={
        "type": "object",
        "properties": {
            "repo_path": {
                "type": "string",
                "description": "Absolute path to the git repository"
            },
            "file_path": {
                "type": "string",
                "description": "Optional: specific file to diff"
            }
        },
        "required": ["repo_path"]
    }
)
async def git_diff(args: Dict[str, Any]) -> Dict[str, Any]:
    """Show git diff"""
    try:
        command = ['diff']
        if 'file_path' in args:
            command.append(args['file_path'])

        stdout, stderr, code = run_git_command(args['repo_path'], command)

        return {
            "content": [{
                "type": "text",
                "text": f"Git diff:\n{stdout if stdout else 'No changes'}"
            }]
        }
    except Exception as e:
        return {
            "content": [{
                "type": "text",
                "text": f"Error getting diff: {str(e)}"
            }],
            "isError": True
        }
