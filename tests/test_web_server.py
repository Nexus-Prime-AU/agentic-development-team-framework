"""
Unit tests for web server (app.py).

Tests all API endpoints with 100% coverage.
"""

import os
import json
import pytest
import tempfile
from unittest.mock import Mock, patch, MagicMock
from flask import Flask

from src.web_server.app import app, data_store, process_manager


@pytest.fixture
def client():
    """Flask test client."""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def mock_data_store(monkeypatch):
    """Mock data store for testing."""
    mock_store = Mock()
    monkeypatch.setattr('src.web_server.app.data_store', mock_store)
    return mock_store


@pytest.fixture
def mock_process_manager(monkeypatch):
    """Mock process manager for testing."""
    mock_pm = Mock()
    monkeypatch.setattr('src.web_server.app.process_manager', mock_pm)
    return mock_pm


class TestHealthCheck:
    """Test health check endpoint."""

    def test_health_check_returns_200(self, client):
        """Test that health check returns 200 status."""
        response = client.get('/api/health')
        assert response.status_code == 200

    def test_health_check_returns_healthy_status(self, client):
        """Test that health check returns healthy status."""
        response = client.get('/api/health')
        data = json.loads(response.data)
        assert data['status'] == 'healthy'


class TestListProjects:
    """Test list projects endpoint."""

    def test_list_projects_success(self, client, mock_data_store):
        """Test successful project listing."""
        mock_projects = [
            {'id': '123', 'name': 'project1'},
            {'id': '456', 'name': 'project2'}
        ]
        mock_data_store.list_projects.return_value = mock_projects

        response = client.get('/api/projects')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['projects'] == mock_projects
        mock_data_store.list_projects.assert_called_once()

    def test_list_projects_error_handling(self, client, mock_data_store):
        """Test error handling when listing fails."""
        mock_data_store.list_projects.side_effect = Exception('Database error')

        response = client.get('/api/projects')

        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Database error' in data['error']


class TestCreateProject:
    """Test create project endpoint."""

    def test_create_project_success(self, client, mock_data_store, mock_process_manager):
        """Test successful project creation."""
        mock_process_manager.start_project.return_value = (12345, '/logs/test.log')
        mock_data_store.save_project.return_value = 'project-uuid-123'

        with tempfile.TemporaryDirectory() as tmpdir:
            response = client.post('/api/projects',
                json={
                    'path': tmpdir,
                    'git_enabled': True,
                    'max_turns': 300
                },
                content_type='application/json'
            )

            assert response.status_code == 201
            data = json.loads(response.data)
            assert data['project_id'] == 'project-uuid-123'
            assert data['pid'] == 12345
            assert data['log_path'] == '/logs/test.log'

            mock_process_manager.start_project.assert_called_once_with(tmpdir, 300, True)

    def test_create_project_no_json_data(self, client):
        """Test error when no JSON data provided."""
        response = client.post('/api/projects',
            data='not json',
            content_type='text/plain'
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'No JSON data provided' in data['error']

    def test_create_project_missing_path(self, client):
        """Test error when path is missing."""
        response = client.post('/api/projects',
            json={'git_enabled': True},
            content_type='application/json'
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Missing required field: path' in data['error']

    def test_create_project_invalid_path(self, client):
        """Test error when path doesn't exist."""
        response = client.post('/api/projects',
            json={'path': '/nonexistent/path'},
            content_type='application/json'
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Path does not exist' in data['error']

    def test_create_project_process_manager_error(self, client, mock_process_manager):
        """Test error handling when process manager fails."""
        mock_process_manager.start_project.side_effect = RuntimeError('Process start failed')

        with tempfile.TemporaryDirectory() as tmpdir:
            response = client.post('/api/projects',
                json={'path': tmpdir},
                content_type='application/json'
            )

            assert response.status_code == 500
            data = json.loads(response.data)
            assert 'error' in data
            assert 'Process start failed' in data['error']


class TestGetProject:
    """Test get project endpoint."""

    def test_get_project_success(self, client, mock_data_store, mock_process_manager):
        """Test successful project retrieval."""
        mock_project = {
            'id': 'test-123',
            'name': 'test-project',
            'pid': 12345
        }
        mock_data_store.get_project.return_value = mock_project
        mock_process_manager.get_process_status.return_value = True

        response = client.get('/api/projects/test-123')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['project']['id'] == 'test-123'
        assert data['project']['is_running'] is True
        mock_data_store.get_project.assert_called_once_with('test-123')

    def test_get_project_not_found(self, client, mock_data_store):
        """Test error when project not found."""
        mock_data_store.get_project.return_value = None

        response = client.get('/api/projects/nonexistent')

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Project not found' in data['error']

    def test_get_project_no_pid(self, client, mock_data_store):
        """Test project retrieval when no PID exists."""
        mock_project = {
            'id': 'test-123',
            'name': 'test-project'
        }
        mock_data_store.get_project.return_value = mock_project

        response = client.get('/api/projects/test-123')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'is_running' not in data['project']

    def test_get_project_error_handling(self, client, mock_data_store):
        """Test error handling when retrieval fails."""
        mock_data_store.get_project.side_effect = Exception('Database error')

        response = client.get('/api/projects/test-123')

        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'error' in data


class TestDeleteProject:
    """Test delete project endpoint."""

    def test_delete_project_success(self, client, mock_data_store, mock_process_manager):
        """Test successful project deletion/kill."""
        mock_project = {
            'id': 'test-123',
            'name': 'test-project',
            'pid': 12345
        }
        mock_data_store.get_project.return_value = mock_project
        mock_process_manager.kill_project.return_value = {
            'success': True,
            'end_time': '2025-10-09T12:00:00Z',
            'status': 'killed'
        }

        response = client.delete('/api/projects/test-123')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'message' in data
        assert 'killed successfully' in data['message']
        mock_process_manager.kill_project.assert_called_once_with(12345)
        mock_data_store.update_project.assert_called_once_with('test-123', {
            'end_time': '2025-10-09T12:00:00Z',
            'status': 'killed'
        })

    def test_delete_project_not_found(self, client, mock_data_store):
        """Test error when project not found."""
        mock_data_store.get_project.return_value = None

        response = client.delete('/api/projects/nonexistent')

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Project not found' in data['error']

    def test_delete_project_no_pid(self, client, mock_data_store):
        """Test error when project has no PID."""
        mock_project = {
            'id': 'test-123',
            'name': 'test-project'
        }
        mock_data_store.get_project.return_value = mock_project

        response = client.delete('/api/projects/test-123')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'No PID associated with project' in data['error']

    def test_delete_project_already_terminated(self, client, mock_data_store, mock_process_manager):
        """Test when process already terminated."""
        mock_project = {
            'id': 'test-123',
            'name': 'test-project',
            'pid': 12345
        }
        mock_data_store.get_project.return_value = mock_project
        mock_process_manager.kill_project.return_value = {
            'success': False,
            'end_time': '2025-10-09T12:00:00Z',
            'status': 'completed'
        }

        response = client.delete('/api/projects/test-123')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'already terminated' in data['message']
        # Still update end_time and status even if already dead
        mock_data_store.update_project.assert_called_once()

    def test_delete_project_error_handling(self, client, mock_data_store):
        """Test error handling when deletion fails."""
        mock_data_store.get_project.side_effect = Exception('Database error')

        response = client.delete('/api/projects/test-123')

        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'error' in data


class TestGetProjectLogs:
    """Test get project logs endpoint."""

    def test_get_project_logs_success(self, client, mock_data_store):
        """Test successful log retrieval."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write('Log line 1\nLog line 2\n')
            log_path = f.name

        try:
            mock_project = {
                'id': 'test-123',
                'name': 'test-project',
                'log_path': log_path
            }
            mock_data_store.get_project.return_value = mock_project

            response = client.get('/api/projects/test-123/logs')

            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'logs' in data
            assert 'Log line 1' in data['logs']
            assert 'Log line 2' in data['logs']
        finally:
            os.unlink(log_path)

    def test_get_project_logs_project_not_found(self, client, mock_data_store):
        """Test error when project not found."""
        mock_data_store.get_project.return_value = None

        response = client.get('/api/projects/nonexistent/logs')

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Project not found' in data['error']

    def test_get_project_logs_no_log_path(self, client, mock_data_store):
        """Test error when log path is missing."""
        mock_project = {
            'id': 'test-123',
            'name': 'test-project'
        }
        mock_data_store.get_project.return_value = mock_project

        response = client.get('/api/projects/test-123/logs')

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Log file not found' in data['error']

    def test_get_project_logs_file_not_exists(self, client, mock_data_store):
        """Test error when log file doesn't exist."""
        mock_project = {
            'id': 'test-123',
            'name': 'test-project',
            'log_path': '/nonexistent/log.txt'
        }
        mock_data_store.get_project.return_value = mock_project

        response = client.get('/api/projects/test-123/logs')

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Log file not found' in data['error']

    def test_get_project_logs_error_handling(self, client, mock_data_store):
        """Test error handling when log retrieval fails."""
        mock_data_store.get_project.side_effect = Exception('Database error')

        response = client.get('/api/projects/test-123/logs')

        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'error' in data


class TestIndexRoute:
    """Test index route."""

    def test_index_returns_html(self, client):
        """Test that index returns HTML."""
        response = client.get('/')
        assert response.status_code == 200
        assert b'SDLC Framework Manager' in response.data


class TestErrorHandlers:
    """Test error handlers."""

    def test_404_error_handler(self, client):
        """Test 404 error handler."""
        response = client.get('/nonexistent-route')
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Not found' in data['error']

    @patch('src.web_server.app.data_store')
    def test_500_error_handler(self, mock_store, client):
        """Test 500 error handler."""
        # Cause an unhandled exception
        mock_store.list_projects.side_effect = RuntimeError('Unexpected error')

        response = client.get('/api/projects')

        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'error' in data


class TestSecurityPatches:
    """Test security patches for CRITICAL vulnerabilities."""

    def test_status_validation_whitelist(self):
        """Test that status validation whitelist works correctly (CRITICAL-002)."""
        from src.web_server.process_manager import _validate_status, VALID_STATUSES

        # Valid statuses should pass
        assert _validate_status('running') == 'running'
        assert _validate_status('killed') == 'killed'
        assert _validate_status('completed') == 'completed'
        assert _validate_status('failed') == 'failed'

        # Invalid statuses should raise ValueError
        with pytest.raises(ValueError, match="Invalid status"):
            _validate_status('<script>alert("XSS")</script>')

        with pytest.raises(ValueError, match="Invalid status"):
            _validate_status('malicious_status')

        with pytest.raises(ValueError, match="Invalid status"):
            _validate_status('')

        with pytest.raises(ValueError, match="Invalid status"):
            _validate_status('unknown')

    def test_delete_project_invalid_kill_result_type(self, client, mock_data_store, mock_process_manager):
        """Test error handling when kill_project returns wrong type (CRITICAL-003)."""
        mock_project = {'id': 'test-123', 'pid': 12345}
        mock_data_store.get_project.return_value = mock_project

        # Mock kill_project returning invalid type (not dict)
        mock_process_manager.kill_project.return_value = "invalid"

        response = client.delete('/api/projects/test-123')

        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Failed to kill project' in data['error']

    def test_delete_project_missing_end_time(self, client, mock_data_store, mock_process_manager):
        """Test error handling when kill_project result missing end_time (CRITICAL-003)."""
        mock_project = {'id': 'test-123', 'pid': 12345}
        mock_data_store.get_project.return_value = mock_project

        # Mock kill_project returning dict without end_time
        mock_process_manager.kill_project.return_value = {
            'success': True,
            'status': 'killed'
            # Missing 'end_time'
        }

        response = client.delete('/api/projects/test-123')

        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Failed to kill project' in data['error']

    def test_delete_project_missing_status(self, client, mock_data_store, mock_process_manager):
        """Test error handling when kill_project result missing status (CRITICAL-003)."""
        mock_project = {'id': 'test-123', 'pid': 12345}
        mock_data_store.get_project.return_value = mock_project

        # Mock kill_project returning dict without status
        mock_process_manager.kill_project.return_value = {
            'success': True,
            'end_time': '2025-10-09T12:00:00Z'
            # Missing 'status'
        }

        response = client.delete('/api/projects/test-123')

        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Failed to kill project' in data['error']

    def test_delete_project_whitelisted_status_only(self, client, mock_data_store, mock_process_manager):
        """Test that delete endpoint only accepts whitelisted status values (CRITICAL-002)."""
        mock_project = {'id': 'test-123', 'pid': 12345}
        mock_data_store.get_project.return_value = mock_project

        # Test with valid whitelisted status
        mock_process_manager.kill_project.return_value = {
            'success': True,
            'end_time': '2025-10-09T12:00:00Z',
            'status': 'killed'
        }

        response = client.delete('/api/projects/test-123')
        assert response.status_code == 200

        # Verify status was from whitelist
        update_args = mock_data_store.update_project.call_args[0][1]
        assert update_args['status'] in ['running', 'killed', 'completed', 'failed']


class TestMainFunction:
    """Test main() function."""

    @patch('src.web_server.app.app.run')
    @patch.dict(os.environ, {'PORT': '8080', 'DEBUG': 'true'})
    def test_main_with_env_vars(self, mock_run):
        """Test main function with environment variables."""
        from src.web_server.app import main

        main()

        mock_run.assert_called_once_with(host='0.0.0.0', port=8080, debug=True)

    @patch('src.web_server.app.app.run')
    @patch.dict(os.environ, {}, clear=True)
    def test_main_with_defaults(self, mock_run):
        """Test main function with default values."""
        from src.web_server.app import main

        main()

        mock_run.assert_called_once_with(host='0.0.0.0', port=5000, debug=False)
