"""
SDLC-Specific Tools for Agents

These tools allow agents to work with SDLC artifacts like requirements, PRDs, tasks, etc.
"""

from pathlib import Path
from typing import Dict, Any
from claude_agent_sdk import tool


@tool(
    name="read_requirements",
    description="Read the requirements file for a specific issue",
    input_schema={
        "type": "object",
        "properties": {
            "issue_number": {
                "type": "string",
                "description": "The issue number"
            },
            "requirements_dir": {
                "type": "string",
                "description": "Path to requirements directory"
            }
        },
        "required": ["issue_number", "requirements_dir"]
    }
)
async def read_requirements(args: Dict[str, Any]) -> Dict[str, Any]:
    """Read requirements file"""
    try:
        req_path = Path(args['requirements_dir']) / f"{args['issue_number']}.txt"

        if not req_path.exists():
            return {
                "content": [{
                    "type": "text",
                    "text": f"Error: Requirements file not found: {req_path}"
                }],
                "isError": True
            }

        content = req_path.read_text(encoding='utf-8')
        return {
            "content": [{
                "type": "text",
                "text": f"Requirements for issue {args['issue_number']}:\n\n{content}"
            }]
        }
    except Exception as e:
        return {
            "content": [{
                "type": "text",
                "text": f"Error reading requirements: {str(e)}"
            }],
            "isError": True
        }


@tool(
    name="write_prd",
    description="Write a Product Requirements Document for an issue",
    input_schema={
        "type": "object",
        "properties": {
            "issue_number": {
                "type": "string",
                "description": "The issue number"
            },
            "issue_title": {
                "type": "string",
                "description": "The issue title (for directory naming)"
            },
            "content": {
                "type": "string",
                "description": "The PRD content in markdown format"
            },
            "issues_dir": {
                "type": "string",
                "description": "Path to issues directory"
            }
        },
        "required": ["issue_number", "issue_title", "content", "issues_dir"]
    }
)
async def write_prd(args: Dict[str, Any]) -> Dict[str, Any]:
    """Write PRD to issues directory"""
    try:
        # Create issue directory
        issue_slug = args['issue_title'].lower().replace(' ', '-')
        issue_dir = Path(args['issues_dir']) / f"issue-{args['issue_number']}-{issue_slug}"
        issue_dir.mkdir(parents=True, exist_ok=True)

        # Write PRD
        prd_path = issue_dir / "PRD.md"
        prd_path.write_text(args['content'], encoding='utf-8')

        return {
            "content": [{
                "type": "text",
                "text": f"Successfully wrote PRD to {prd_path}"
            }]
        }
    except Exception as e:
        return {
            "content": [{
                "type": "text",
                "text": f"Error writing PRD: {str(e)}"
            }],
            "isError": True
        }


@tool(
    name="read_prd",
    description="Read the Product Requirements Document for an issue",
    input_schema={
        "type": "object",
        "properties": {
            "issue_number": {
                "type": "string",
                "description": "The issue number"
            },
            "issues_dir": {
                "type": "string",
                "description": "Path to issues directory"
            }
        },
        "required": ["issue_number", "issues_dir"]
    }
)
async def read_prd(args: Dict[str, Any]) -> Dict[str, Any]:
    """Read PRD from issues directory"""
    try:
        issues_path = Path(args['issues_dir'])

        # Find the issue directory
        issue_dirs = list(issues_path.glob(f"issue-{args['issue_number']}-*"))

        if not issue_dirs:
            return {
                "content": [{
                    "type": "text",
                    "text": f"Error: No issue directory found for issue {args['issue_number']}"
                }],
                "isError": True
            }

        prd_path = issue_dirs[0] / "PRD.md"

        if not prd_path.exists():
            return {
                "content": [{
                    "type": "text",
                    "text": f"Error: PRD not found at {prd_path}"
                }],
                "isError": True
            }

        content = prd_path.read_text(encoding='utf-8')
        return {
            "content": [{
                "type": "text",
                "text": f"PRD for issue {args['issue_number']}:\n\n{content}"
            }]
        }
    except Exception as e:
        return {
            "content": [{
                "type": "text",
                "text": f"Error reading PRD: {str(e)}"
            }],
            "isError": True
        }


@tool(
    name="write_engineering_tasks",
    description="Write engineering tasks breakdown for an issue",
    input_schema={
        "type": "object",
        "properties": {
            "issue_number": {
                "type": "string",
                "description": "The issue number"
            },
            "content": {
                "type": "string",
                "description": "The engineering tasks content in markdown format"
            },
            "issues_dir": {
                "type": "string",
                "description": "Path to issues directory"
            }
        },
        "required": ["issue_number", "content", "issues_dir"]
    }
)
async def write_engineering_tasks(args: Dict[str, Any]) -> Dict[str, Any]:
    """Write engineering tasks to issues directory"""
    try:
        issues_path = Path(args['issues_dir'])

        # Find the issue directory
        issue_dirs = list(issues_path.glob(f"issue-{args['issue_number']}-*"))

        if not issue_dirs:
            return {
                "content": [{
                    "type": "text",
                    "text": f"Error: No issue directory found for issue {args['issue_number']}"
                }],
                "isError": True
            }

        # Write tasks
        tasks_path = issue_dirs[0] / "engineering-tasks.md"
        tasks_path.write_text(args['content'], encoding='utf-8')

        return {
            "content": [{
                "type": "text",
                "text": f"Successfully wrote engineering tasks to {tasks_path}"
            }]
        }
    except Exception as e:
        return {
            "content": [{
                "type": "text",
                "text": f"Error writing engineering tasks: {str(e)}"
            }],
            "isError": True
        }


@tool(
    name="read_engineering_tasks",
    description="Read the engineering tasks for an issue",
    input_schema={
        "type": "object",
        "properties": {
            "issue_number": {
                "type": "string",
                "description": "The issue number"
            },
            "issues_dir": {
                "type": "string",
                "description": "Path to issues directory"
            }
        },
        "required": ["issue_number", "issues_dir"]
    }
)
async def read_engineering_tasks(args: Dict[str, Any]) -> Dict[str, Any]:
    """Read engineering tasks from issues directory"""
    try:
        issues_path = Path(args['issues_dir'])

        # Find the issue directory
        issue_dirs = list(issues_path.glob(f"issue-{args['issue_number']}-*"))

        if not issue_dirs:
            return {
                "content": [{
                    "type": "text",
                    "text": f"Error: No issue directory found for issue {args['issue_number']}"
                }],
                "isError": True
            }

        tasks_path = issue_dirs[0] / "engineering-tasks.md"

        if not tasks_path.exists():
            return {
                "content": [{
                    "type": "text",
                    "text": f"Error: Engineering tasks not found at {tasks_path}"
                }],
                "isError": True
            }

        content = tasks_path.read_text(encoding='utf-8')
        return {
            "content": [{
                "type": "text",
                "text": f"Engineering tasks for issue {args['issue_number']}:\n\n{content}"
            }]
        }
    except Exception as e:
        return {
            "content": [{
                "type": "text",
                "text": f"Error reading engineering tasks: {str(e)}"
            }],
            "isError": True
        }
