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
from typing import Tuple, Optional
from datetime import datetime
import psutil

logger = logging.getLogger(__name__)


class ProcessManager:
    """Manages SDLC process lifecycle."""

    def __init__(self) -> None:
        """Initialize the ProcessManager."""
        self.project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.logs_dir = os.path.join(self.project_root, 'logs')
        os.makedirs(self.logs_dir, exist_ok=True)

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
            RuntimeError: If process launch fails
        """
        # Validate project path
        if not os.path.exists(project_path):
            raise ValueError(f"Project path does not exist: {project_path}")

        # Generate log file path
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        project_name = os.path.basename(project_path)
        log_filename = f"{project_name}_{timestamp}.log"
        log_path = os.path.join(self.logs_dir, log_filename)

        # Build command
        run_script = os.path.join(self.project_root, 'run_sdlc.py')
        if not os.path.exists(run_script):
            raise RuntimeError(f"run_sdlc.py not found at {run_script}")

        cmd = [
            'python3',
            run_script,
            '--project-path', project_path,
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

    def kill_project(self, pid: int) -> bool:
        """
        Kill process and all children.

        Args:
            pid: Process ID to kill

        Returns:
            True if killed, False if already dead
        """
        try:
            if not self.get_process_status(pid):
                logger.info(f"Process {pid} already terminated")
                return False

            # Get process and all children
            try:
                parent = psutil.Process(pid)
                children = parent.children(recursive=True)

                # Kill children first
                for child in children:
                    try:
                        logger.info(f"Killing child process {child.pid}")
                        child.kill()
                    except psutil.NoSuchProcess:
                        pass

                # Kill parent
                logger.info(f"Killing parent process {pid}")
                parent.kill()

                # Wait for process to terminate
                parent.wait(timeout=5)
                logger.info(f"Successfully killed process {pid}")
                return True

            except psutil.NoSuchProcess:
                logger.info(f"Process {pid} not found")
                return False

        except Exception as e:
            logger.error(f"Error killing process {pid}: {e}")
            # Try alternative method using os.killpg
            try:
                os.killpg(os.getpgid(pid), signal.SIGKILL)
                logger.info(f"Killed process group for PID {pid}")
                return True
            except Exception as fallback_error:
                logger.error(f"Fallback kill also failed: {fallback_error}")
                return False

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
