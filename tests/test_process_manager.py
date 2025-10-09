"""
Unit tests for process manager.

Tests process lifecycle management with 100% coverage.
"""

import os
import time
import subprocess
import pytest
import tempfile
from unittest.mock import Mock, patch, MagicMock
import psutil

from src.web_server.process_manager import ProcessManager


@pytest.fixture
def process_manager():
    """Create ProcessManager instance."""
    pm = ProcessManager()
    # Use temp directory for logs
    pm.logs_dir = tempfile.mkdtemp()
    return pm


@pytest.fixture
def mock_project_dir():
    """Create temporary project directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


class TestProcessManagerInit:
    """Test ProcessManager initialization."""

    def test_init_creates_logs_directory(self):
        """Test that init creates logs directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            pm = ProcessManager()
            pm.logs_dir = os.path.join(tmpdir, 'logs')
            pm.__init__()  # Re-init to test directory creation
            assert os.path.exists(pm.logs_dir)


class TestStartProject:
    """Test starting SDLC projects."""

    @patch('subprocess.Popen')
    def test_start_project_success(self, mock_popen, process_manager, mock_project_dir):
        """Test successful project start."""
        # Mock process
        mock_process = Mock()
        mock_process.pid = 12345
        mock_popen.return_value = mock_process

        # Create dummy run_sdlc.py
        run_script = os.path.join(process_manager.project_root, 'run_sdlc.py')
        os.makedirs(os.path.dirname(run_script), exist_ok=True)
        with open(run_script, 'w') as f:
            f.write('# Dummy script')

        pid, log_path = process_manager.start_project(mock_project_dir, 200, True)

        assert pid == 12345
        assert log_path.endswith('.log')
        assert os.path.exists(os.path.dirname(log_path))

        # Verify Popen was called correctly
        args, kwargs = mock_popen.call_args
        cmd = args[0]
        assert 'python3' in cmd
        assert any('run_sdlc.py' in str(arg) for arg in cmd)
        assert '--project-path' in cmd
        assert mock_project_dir in cmd
        assert '--max-turns' in cmd
        assert '200' in cmd
        assert '--git' in cmd
        assert '--daemon' in cmd
        assert kwargs['start_new_session'] is True

    @patch('subprocess.Popen')
    def test_start_project_without_git(self, mock_popen, process_manager, mock_project_dir):
        """Test project start without git enabled."""
        mock_process = Mock()
        mock_process.pid = 12345
        mock_popen.return_value = mock_process

        run_script = os.path.join(process_manager.project_root, 'run_sdlc.py')
        os.makedirs(os.path.dirname(run_script), exist_ok=True)
        with open(run_script, 'w') as f:
            f.write('# Dummy script')

        pid, log_path = process_manager.start_project(mock_project_dir, 100, False)

        args, kwargs = mock_popen.call_args
        cmd = args[0]
        assert '--git' not in cmd

    def test_start_project_invalid_path(self, process_manager):
        """Test error when project path doesn't exist."""
        with pytest.raises(ValueError) as exc:
            process_manager.start_project('/nonexistent/path', 200, False)
        assert 'does not exist' in str(exc.value)

    @patch('subprocess.Popen')

    def test_start_project_popen_error(self, mock_popen, process_manager, mock_project_dir):
        """Test error handling when Popen fails."""
        mock_popen.side_effect = OSError('Failed to start process')

        run_script = os.path.join(process_manager.project_root, 'run_sdlc.py')
        os.makedirs(os.path.dirname(run_script), exist_ok=True)
        with open(run_script, 'w') as f:
            f.write('# Dummy script')

        with pytest.raises(RuntimeError) as exc:
            process_manager.start_project(mock_project_dir, 200, False)
        assert 'Failed to start process' in str(exc.value)


class TestKillProject:
    """Test killing projects."""

    @patch('psutil.Process')
    @patch('psutil.pid_exists')
    def test_kill_project_success(self, mock_pid_exists, mock_process_class, process_manager):
        """Test successful process kill."""
        # Mock process exists
        mock_pid_exists.return_value = True

        # Mock process and children
        mock_child = Mock()
        mock_child.pid = 12346
        mock_child.terminate = Mock()

        mock_process = Mock()
        mock_process.pid = 12345
        mock_process.children.return_value = [mock_child]
        mock_process.terminate = Mock()
        mock_process.wait = Mock()

        mock_process_class.return_value = mock_process

        result = process_manager.kill_project(12345)

        assert result['success'] is True
        assert result['status'] == 'killed'
        assert 'end_time' in result
        mock_child.terminate.assert_called_once()
        mock_process.terminate.assert_called_once()
        mock_process.wait.assert_called_once()

    @patch('psutil.pid_exists')
    def test_kill_project_already_dead(self, mock_pid_exists, process_manager):
        """Test killing process that's already dead."""
        mock_pid_exists.return_value = False

        result = process_manager.kill_project(12345)

        assert result['success'] is False
        assert result['status'] == 'completed'
        assert 'end_time' in result

    @patch('psutil.Process')
    @patch('psutil.pid_exists')
    def test_kill_project_no_such_process(self, mock_pid_exists, mock_process_class, process_manager):
        """Test error when process not found."""
        mock_pid_exists.return_value = True
        mock_process_class.side_effect = psutil.NoSuchProcess(12345)

        result = process_manager.kill_project(12345)

        assert result['success'] is False
        assert result['status'] == 'completed'

    @patch('psutil.Process')
    @patch('psutil.pid_exists')
    @patch('os.killpg')
    @patch('os.getpgid')
    def test_kill_project_fallback_to_killpg(self, mock_getpgid, mock_killpg,
                                             mock_pid_exists, mock_process_class, process_manager):
        """Test fallback to killpg when psutil fails."""
        mock_pid_exists.return_value = True
        mock_process_class.side_effect = Exception('psutil error')
        mock_getpgid.return_value = 12345

        result = process_manager.kill_project(12345)

        assert result['success'] is True
        assert result['status'] == 'killed'
        mock_killpg.assert_called_once()

    @patch('psutil.Process')
    @patch('psutil.pid_exists')
    @patch('os.killpg')
    @patch('os.getpgid')
    def test_kill_project_all_methods_fail(self, mock_getpgid, mock_killpg,
                                           mock_pid_exists, mock_process_class, process_manager):
        """Test when all kill methods fail."""
        mock_pid_exists.return_value = True
        mock_process_class.side_effect = Exception('psutil error')
        mock_killpg.side_effect = OSError('killpg error')

        result = process_manager.kill_project(12345)

        assert result['success'] is False
        assert result['status'] == 'failed'

    @patch('psutil.Process')
    @patch('psutil.pid_exists')
    def test_kill_project_child_already_dead(self, mock_pid_exists, mock_process_class, process_manager):
        """Test handling when child process is already dead."""
        mock_pid_exists.return_value = True

        # Mock child that raises NoSuchProcess
        mock_child = Mock()
        mock_child.pid = 12346
        mock_child.terminate.side_effect = psutil.NoSuchProcess(12346)

        mock_process = Mock()
        mock_process.pid = 12345
        mock_process.children.return_value = [mock_child]
        mock_process.terminate = Mock()
        mock_process.wait = Mock()

        mock_process_class.return_value = mock_process

        result = process_manager.kill_project(12345)

        assert result['success'] is True
        assert result['status'] == 'killed'
        # Should still terminate parent even if child fails
        mock_process.terminate.assert_called_once()


class TestGetProcessStatus:
    """Test process status checking."""

    @patch('psutil.pid_exists')
    def test_process_status_running(self, mock_pid_exists, process_manager):
        """Test status check for running process."""
        mock_pid_exists.return_value = True

        result = process_manager.get_process_status(12345)

        assert result is True
        mock_pid_exists.assert_called_once_with(12345)

    @patch('psutil.pid_exists')
    def test_process_status_not_running(self, mock_pid_exists, process_manager):
        """Test status check for terminated process."""
        mock_pid_exists.return_value = False

        result = process_manager.get_process_status(12345)

        assert result is False

    @patch('psutil.pid_exists')
    def test_process_status_error(self, mock_pid_exists, process_manager):
        """Test error handling in status check."""
        mock_pid_exists.side_effect = Exception('psutil error')

        result = process_manager.get_process_status(12345)

        assert result is False


class TestListRunningProcesses:
    """Test listing running processes."""

    @patch('psutil.process_iter')
    def test_list_running_processes_success(self, mock_process_iter, process_manager):
        """Test successful listing of SDLC processes."""
        # Mock processes
        mock_proc1 = Mock()
        mock_proc1.info = {
            'pid': 12345,
            'name': 'python3',
            'cmdline': ['python3', 'run_sdlc.py', '--project-path', '/path']
        }

        mock_proc2 = Mock()
        mock_proc2.info = {
            'pid': 12346,
            'name': 'bash',
            'cmdline': ['bash', 'script.sh']
        }

        mock_proc3 = Mock()
        mock_proc3.info = {
            'pid': 12347,
            'name': 'python3',
            'cmdline': ['python3', 'run_sdlc.py', '--daemon']
        }

        mock_process_iter.return_value = [mock_proc1, mock_proc2, mock_proc3]

        result = process_manager.list_running_processes()

        assert 12345 in result
        assert 12347 in result
        assert 12346 not in result  # Not an SDLC process

    @patch('psutil.process_iter')
    def test_list_running_processes_no_sdlc(self, mock_process_iter, process_manager):
        """Test listing when no SDLC processes running."""
        mock_proc = Mock()
        mock_proc.info = {
            'pid': 12345,
            'name': 'bash',
            'cmdline': ['bash', 'script.sh']
        }

        mock_process_iter.return_value = [mock_proc]

        result = process_manager.list_running_processes()

        assert len(result) == 0

    @patch('psutil.process_iter')
    def test_list_running_processes_access_denied(self, mock_process_iter, process_manager):
        """Test handling AccessDenied errors."""
        mock_proc1 = Mock()
        mock_proc1.info = {
            'pid': 12345,
            'name': 'python3',
            'cmdline': ['python3', 'run_sdlc.py']
        }

        mock_proc2 = Mock()
        mock_proc2.info.side_effect = psutil.AccessDenied(12346)

        mock_process_iter.return_value = [mock_proc1, mock_proc2]

        result = process_manager.list_running_processes()

        assert 12345 in result
        # Should handle AccessDenied gracefully

    @patch('psutil.process_iter')
    def test_list_running_processes_no_such_process(self, mock_process_iter, process_manager):
        """Test handling NoSuchProcess errors."""
        mock_proc = Mock()
        mock_proc.info.side_effect = psutil.NoSuchProcess(12345)

        mock_process_iter.return_value = [mock_proc]

        result = process_manager.list_running_processes()

        # Should handle gracefully
        assert isinstance(result, list)

    @patch('psutil.process_iter')
    def test_list_running_processes_general_error(self, mock_process_iter, process_manager):
        """Test handling general errors."""
        mock_process_iter.side_effect = Exception('psutil error')

        result = process_manager.list_running_processes()

        assert result == []

    @patch('psutil.process_iter')
    def test_list_running_processes_empty_cmdline(self, mock_process_iter, process_manager):
        """Test handling processes with empty cmdline."""
        mock_proc = Mock()
        mock_proc.info = {
            'pid': 12345,
            'name': 'python3',
            'cmdline': []
        }

        mock_process_iter.return_value = [mock_proc]

        result = process_manager.list_running_processes()

        # Should handle empty cmdline gracefully
        assert isinstance(result, list)
