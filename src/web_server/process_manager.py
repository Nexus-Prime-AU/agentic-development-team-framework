"""
Process Manager for SDLC Framework.

This module manages SDLC process lifecycle:
- Starting processes as background daemons
- Tracking PIDs
- Killing processes reliably
- Checking process status
"""

import os
import subprocess
import signal
import logging
from typing import Tuple, Optional, List
from datetime import datetime
from pathlib import Path
import psutil

logger = logging.getLogger(__name__)

# SECURITY FIX (CRITICAL-002): Status value whitelist for validation
VALID_STATUSES = frozenset(['running', 'killed', 'completed', 'failed'])


def _validate_status(status: str) -> str:
    """
    Validate status value against whitelist.

    This prevents injection attacks via the status field and ensures
    database integrity.

    Args:
        status: Status string to validate

    Returns:
        Validated status string

    Raises:
        ValueError: If status is not in whitelist

    Security:
        Defense against CRITICAL-002 (Status Field Injection)
    """
    if status not in VALID_STATUSES:
        logger.error(f"Security: Invalid status value rejected: {status}")
        raise ValueError(f"Invalid status value: {status}")
    return status


class ProcessManager:
    """Manages SDLC process lifecycle."""

    # Define allowed base directories for projects (security whitelist)
    ALLOWED_PROJECT_BASES = [
        Path('/Users/shanespeering/Dev'),
        Path('/opt/sdlc/projects'),
        Path('/home/sdlc/projects')
    ]

    def __init__(self) -> None:
        """Initialize the ProcessManager."""
        self.project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.logs_dir = os.path.join(self.project_root, 'logs')
        os.makedirs(self.logs_dir, exist_ok=True)

    def _validate_project_path(self, project_path: str) -> Path:
        """
        Validate project path against security criteria.

        Args:
            project_path: User-supplied project path

        Returns:
            Validated Path object

        Raises:
            ValueError: If path is invalid or unsafe
        """
        # Reject obviously malicious input - check for shell metacharacters
        forbidden_chars = [';', '|', '&', '`', '$', '(', ')', '\n', '\r', '\0']
        if any(char in project_path for char in forbidden_chars):
            raise ValueError("Path contains forbidden characters")

        # Convert to absolute path and resolve symlinks
        try:
            path = Path(project_path).resolve()
        except Exception as e:
            raise ValueError(f"Invalid path format: {e}")

        # Check if path exists
        if not path.exists():
            raise ValueError(f"Path does not exist: {project_path}")

        # Check if path is a directory
        if not path.is_dir():
            raise ValueError(f"Path is not a directory: {project_path}")

        # Verify path is under allowed bases
        is_allowed = False
        for base in self.ALLOWED_PROJECT_BASES:
            try:
                # Check if path is relative to allowed base
                path.relative_to(base)
                is_allowed = True
                break
            except ValueError:
                # Not relative to this base, try next
                continue

        if not is_allowed:
            raise ValueError(f"Path not in allowed directories: {project_path}")

        # Additional: Check for symlink attacks
        if path.is_symlink():
            real_path = path.resolve()
            is_allowed = False
            for base in self.ALLOWED_PROJECT_BASES:
                try:
                    real_path.relative_to(base)
                    is_allowed = True
                    break
                except ValueError:
                    continue

            if not is_allowed:
                raise ValueError("Symlink points outside allowed directories")

        return path

    def start_project(
        self,
        project_path: str,
        max_turns: int = 200,
        git_enabled: bool = False
    ) -> Tuple[int, str]:
        """
        Launch SDLC process as a background daemon.

        Args:
            project_path: Absolute path to the project directory
            max_turns: Maximum conversation turns (default: 200)
            git_enabled: Whether Git integration is enabled

        Returns:
            Tuple of (PID, log_path)

        Raises:
            ValueError: If input validation fails
            RuntimeError: If process launch fails
        """
        # Validate project path (prevents command injection)
        validated_path = self._validate_project_path(project_path)

        # Validate max_turns with bounds checking
        if not isinstance(max_turns, int) or max_turns < 1 or max_turns > 1000:
            raise ValueError("max_turns must be an integer between 1 and 1000")

        # Generate log file path
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        project_name = validated_path.name
        log_filename = f"{project_name}_{timestamp}.log"
        log_path = os.path.join(self.logs_dir, log_filename)

        # Build command - use run_sdlc.py with Claude Agent SDK
        # The SDK will spawn 'claude' CLI subprocess with its own MCP servers
        run_script = os.path.join(self.project_root, 'run_sdlc.py')
        if not os.path.exists(run_script):
            raise RuntimeError(f"run_sdlc.py not found at {run_script}")

        # Use str(validated_path) to get the safe, validated path string
        safe_path = str(validated_path)

        cmd = [
            'python3',
            run_script,
            '--project-path', safe_path,  # Now validated and safe
            '--max-turns', str(max_turns),
            '--daemon'  # Run in daemon mode
        ]

        if git_enabled:
            cmd.append('--git')

        logger.info(f"Starting SDLC process: {' '.join(cmd)}")

        # Launch process
        try:
            with open(log_path, 'w') as log_file:
                process = subprocess.Popen(
                    cmd,
                    stdout=log_file,
                    stderr=subprocess.STDOUT,
                    start_new_session=True,  # Create new process group
                    cwd=self.project_root
                )

            pid = process.pid
            logger.info(f"SDLC process started with PID {pid}, logs at {log_path}")

            return pid, log_path

        except Exception as e:
            logger.error(f"Failed to start SDLC process: {e}")
            raise RuntimeError(f"Failed to start process: {e}")

    def kill_project(self, pid: int) -> dict:
        """
        Kill process and all children with graceful shutdown attempt.

        Args:
            pid: Process ID to kill

        Returns:
            Dict with 'success' (bool), 'end_time' (str), and 'status' (str)
        """
        end_time = datetime.utcnow().isoformat() + 'Z'

        try:
            if not self.get_process_status(pid):
                logger.info(f"Process {pid} already terminated")
                return {
                    'success': False,
                    'end_time': end_time,
                    'status': _validate_status('completed')  # Already dead
                }

            # Get process and all children
            try:
                parent = psutil.Process(pid)
                children = parent.children(recursive=True)

                # Try graceful shutdown first (SIGTERM)
                for child in children:
                    try:
                        logger.info(f"Sending SIGTERM to child process {child.pid}")
                        child.terminate()
                    except psutil.NoSuchProcess:
                        pass

                # Terminate parent gracefully
                logger.info(f"Sending SIGTERM to parent process {pid}")
                parent.terminate()

                # Wait for graceful shutdown (5 seconds)
                try:
                    parent.wait(timeout=5)
                    logger.info(f"Successfully terminated process {pid} gracefully")
                    return {
                        'success': True,
                        'end_time': end_time,
                        'status': _validate_status('killed')
                    }
                except psutil.TimeoutExpired:
                    # Graceful shutdown failed, force kill
                    logger.warning(f"Graceful shutdown timed out for {pid}, forcing kill")

                    # Force kill children
                    for child in parent.children(recursive=True):
                        try:
                            logger.info(f"Force killing child process {child.pid}")
                            child.kill()
                        except psutil.NoSuchProcess:
                            pass

                    # Force kill parent
                    logger.info(f"Force killing parent process {pid}")
                    parent.kill()

                    # Wait for forced kill
                    parent.wait(timeout=5)
                    logger.info(f"Successfully force killed process {pid}")
                    return {
                        'success': True,
                        'end_time': end_time,
                        'status': _validate_status('killed')
                    }

            except psutil.NoSuchProcess:
                logger.info(f"Process {pid} not found")
                return {
                    'success': False,
                    'end_time': end_time,
                    'status': _validate_status('completed')
                }

        except Exception as e:
            logger.error(f"Error killing process {pid}: {e}")
            # Try alternative method using os.killpg
            try:
                os.killpg(os.getpgid(pid), signal.SIGKILL)
                logger.info(f"Killed process group for PID {pid}")
                return {
                    'success': True,
                    'end_time': end_time,
                    'status': _validate_status('killed')
                }
            except Exception as fallback_error:
                logger.error(f"Fallback kill also failed: {fallback_error}")
                return {
                    'success': False,
                    'end_time': end_time,
                    'status': _validate_status('failed')
                }

    def get_process_status(self, pid: int) -> bool:
        """
        Check if process is still running.

        Args:
            pid: Process ID to check

        Returns:
            True if running, False otherwise
        """
        try:
            return psutil.pid_exists(pid)
        except Exception as e:
            logger.error(f"Error checking process status for PID {pid}: {e}")
            return False

    def list_running_processes(self) -> list:
        """
        Get all active SDLC processes.

        Returns:
            List of running process PIDs
        """
        running_pids = []
        try:
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    cmdline = proc.info.get('cmdline', [])
                    if cmdline and 'run_sdlc.py' in ' '.join(cmdline):
                        running_pids.append(proc.info['pid'])
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
        except Exception as e:
            logger.error(f"Error listing running processes: {e}")

        return running_pids
