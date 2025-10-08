"""
File Operation Tools for SDLC Agents

These tools allow agents to read and write files in the file system.
"""

from pathlib import Path
from typing import Dict, Any
from claude_agent_sdk import tool


@tool(
    name="read_file",
    description="Read the contents of a file",
    input_schema={
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "Absolute path to the file to read"
            }
        },
        "required": ["path"]
    }
)
async def read_file(args: Dict[str, Any]) -> Dict[str, Any]:
    """Read file contents and return as text"""
    try:
        path = Path(args['path'])
        if not path.exists():
            return {
                "content": [{
                    "type": "text",
                    "text": f"Error: File not found: {path}"
                }],
                "isError": True
            }

        content = path.read_text(encoding='utf-8')
        return {
            "content": [{
                "type": "text",
                "text": content
            }]
        }
    except Exception as e:
        return {
            "content": [{
                "type": "text",
                "text": f"Error reading file: {str(e)}"
            }],
            "isError": True
        }


@tool(
    name="write_file",
    description="Write content to a file, creating directories if needed",
    input_schema={
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "Absolute path to the file to write"
            },
            "content": {
                "type": "string",
                "description": "Content to write to the file"
            }
        },
        "required": ["path", "content"]
    }
)
async def write_file(args: Dict[str, Any]) -> Dict[str, Any]:
    """Write content to a file, creating parent directories as needed"""
    try:
        path = Path(args['path'])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(args['content'], encoding='utf-8')

        return {
            "content": [{
                "type": "text",
                "text": f"Successfully wrote to {path}"
            }]
        }
    except Exception as e:
        return {
            "content": [{
                "type": "text",
                "text": f"Error writing file: {str(e)}"
            }],
            "isError": True
        }


@tool(
    name="list_files",
    description="List files and directories in a directory",
    input_schema={
        "type": "object",
        "properties": {
            "directory": {
                "type": "string",
                "description": "Absolute path to the directory to list"
            },
            "pattern": {
                "type": "string",
                "description": "Optional glob pattern to filter files (e.g., '*.ts', '**/*.tsx')"
            }
        },
        "required": ["directory"]
    }
)
async def list_files(args: Dict[str, Any]) -> Dict[str, Any]:
    """List files in a directory, optionally filtered by glob pattern"""
    try:
        directory = Path(args['directory'])
        if not directory.exists():
            return {
                "content": [{
                    "type": "text",
                    "text": f"Error: Directory not found: {directory}"
                }],
                "isError": True
            }

        pattern = args.get('pattern', '*')
        files = sorted([str(f.relative_to(directory)) for f in directory.glob(pattern)])

        file_list = "\n".join(files) if files else "No files found"

        return {
            "content": [{
                "type": "text",
                "text": f"Files in {directory}:\n{file_list}"
            }]
        }
    except Exception as e:
        return {
            "content": [{
                "type": "text",
                "text": f"Error listing files: {str(e)}"
            }],
            "isError": True
        }
