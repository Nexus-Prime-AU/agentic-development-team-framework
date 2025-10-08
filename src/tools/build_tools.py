"""
Build and Test Tools for SDLC Agents

These tools allow agents to run builds, tests, and shell commands.
"""

import subprocess
import asyncio
from typing import Dict, Any
from claude_agent_sdk import tool


@tool(
    name="run_command",
    description="Execute a shell command in a specific directory",
    input_schema={
        "type": "object",
        "properties": {
            "command": {
                "type": "string",
                "description": "The shell command to execute"
            },
            "cwd": {
                "type": "string",
                "description": "Working directory to execute the command in"
            },
            "timeout": {
                "type": "number",
                "description": "Timeout in seconds (default: 300)",
                "default": 300
            }
        },
        "required": ["command", "cwd"]
    }
)
async def run_command(args: Dict[str, Any]) -> Dict[str, Any]:
    """Execute a shell command"""
    try:
        timeout = args.get('timeout', 300)

        process = await asyncio.create_subprocess_shell(
            args['command'],
            cwd=args['cwd'],
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )

        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=timeout
            )
        except asyncio.TimeoutError:
            process.kill()
            await process.wait()
            return {
                "content": [{
                    "type": "text",
                    "text": f"Command timed out after {timeout} seconds"
                }],
                "isError": True
            }

        output = stdout.decode('utf-8') if stdout else ""
        error = stderr.decode('utf-8') if stderr else ""

        result_text = f"Command: {args['command']}\n"
        result_text += f"Exit code: {process.returncode}\n\n"

        if output:
            result_text += f"STDOUT:\n{output}\n"
        if error:
            result_text += f"STDERR:\n{error}\n"

        return {
            "content": [{
                "type": "text",
                "text": result_text
            }],
            "isError": process.returncode != 0
        }

    except Exception as e:
        return {
            "content": [{
                "type": "text",
                "text": f"Error executing command: {str(e)}"
            }],
            "isError": True
        }


@tool(
    name="run_build",
    description="Run the project build command (npm run build)",
    input_schema={
        "type": "object",
        "properties": {
            "project_path": {
                "type": "string",
                "description": "Absolute path to the project directory"
            }
        },
        "required": ["project_path"]
    }
)
async def run_build(args: Dict[str, Any]) -> Dict[str, Any]:
    """Run npm run build"""
    return await run_command({
        "command": "npm run build",
        "cwd": args['project_path'],
        "timeout": 600  # 10 minutes for build
    })


@tool(
    name="run_tests",
    description="Run the project test suite",
    input_schema={
        "type": "object",
        "properties": {
            "project_path": {
                "type": "string",
                "description": "Absolute path to the project directory"
            },
            "test_command": {
                "type": "string",
                "description": "Test command to run (default: 'npm test')",
                "default": "npm test"
            }
        },
        "required": ["project_path"]
    }
)
async def run_tests(args: Dict[str, Any]) -> Dict[str, Any]:
    """Run test suite"""
    test_command = args.get('test_command', 'npm test')

    return await run_command({
        "command": test_command,
        "cwd": args['project_path'],
        "timeout": 600  # 10 minutes for tests
    })


@tool(
    name="install_dependencies",
    description="Install project dependencies (npm install)",
    input_schema={
        "type": "object",
        "properties": {
            "project_path": {
                "type": "string",
                "description": "Absolute path to the project directory"
            }
        },
        "required": ["project_path"]
    }
)
async def install_dependencies(args: Dict[str, Any]) -> Dict[str, Any]:
    """Run npm install"""
    return await run_command({
        "command": "npm install",
        "cwd": args['project_path'],
        "timeout": 600  # 10 minutes for install
    })
