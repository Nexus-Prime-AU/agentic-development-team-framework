"""
Security-specific tests for web server.

Tests security controls including:
- Command injection prevention
- Path traversal prevention
- Authentication enforcement
- Input validation
- Security headers
"""

import os
import json
import pytest
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

from src.web_server.app import app
from src.web_server.security import PathValidator, InputValidator, APIKeyAuth


@pytest.fixture
def client():
    """Flask test client."""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def auth_headers():
    """Valid authentication headers."""
    # Set API key for testing
    os.environ['SDLC_API_KEY'] = 'test-api-key-12345'
    return {'X-API-Key': 'test-api-key-12345'}


@pytest.fixture
def mock_process_manager(monkeypatch):
    """Mock process manager."""
    mock_pm = Mock()
    monkeypatch.setattr('src.web_server.app.process_manager', mock_pm)
    return mock_pm


@pytest.fixture
def mock_data_store(monkeypatch):
    """Mock data store."""
    mock_store = Mock()
    monkeypatch.setattr('src.web_server.app.data_store', mock_store)
    return mock_store


class TestCommandInjectionPrevention:
    """Test that command injection is prevented."""

    def test_command_injection_via_semicolon(self, client, auth_headers):
        """Test that semicolon injection is blocked."""
        malicious_path = "/tmp/test; rm -rf /"

        response = client.post('/api/projects',
            json={'path': malicious_path},
            headers=auth_headers
        )

        assert response.status_code in [400, 403]
        data = json.loads(response.data)
        assert 'error' in data

    def test_command_injection_via_pipe(self, client, auth_headers):
        """Test that pipe injection is blocked."""
        malicious_path = "/tmp/test | cat /etc/passwd"

        response = client.post('/api/projects',
            json={'path': malicious_path},
            headers=auth_headers
        )

        assert response.status_code in [400, 403]
        data = json.loads(response.data)
        assert 'error' in data

    def test_command_injection_via_ampersand(self, client, auth_headers):
        """Test that ampersand injection is blocked."""
        malicious_path = "/tmp/test && whoami"

        response = client.post('/api/projects',
            json={'path': malicious_path},
            headers=auth_headers
        )

        assert response.status_code in [400, 403]
        data = json.loads(response.data)
        assert 'error' in data

    def test_command_injection_via_backtick(self, client, auth_headers):
        """Test that backtick injection is blocked."""
        malicious_path = "/tmp/test`whoami`"

        response = client.post('/api/projects',
            json={'path': malicious_path},
            headers=auth_headers
        )

        assert response.status_code in [400, 403]
        data = json.loads(response.data)
        assert 'error' in data

    def test_command_injection_via_dollar(self, client, auth_headers):
        """Test that dollar substitution is blocked."""
        malicious_path = "/tmp/test$(whoami)"

        response = client.post('/api/projects',
            json={'path': malicious_path},
            headers=auth_headers
        )

        assert response.status_code in [400, 403]
        data = json.loads(response.data)
        assert 'error' in data


class TestPathTraversalPrevention:
    """Test that path traversal is prevented."""

    def test_path_validator_rejects_parent_directory(self):
        """Test that parent directory traversal is rejected."""
        with tempfile.TemporaryDirectory() as tmpdir:
            validator = PathValidator(tmpdir)

            # Try to access parent directory
            with pytest.raises(ValueError, match="outside allowed directory"):
                validator.validate_log_path("../etc/passwd")

    def test_path_validator_rejects_absolute_paths_outside(self):
        """Test that absolute paths outside allowed dir are rejected."""
        with tempfile.TemporaryDirectory() as tmpdir:
            validator = PathValidator(tmpdir)

            with pytest.raises(ValueError, match="outside allowed directory"):
                validator.validate_log_path("/etc/passwd")

    def test_path_validator_accepts_valid_paths(self):
        """Test that valid paths within allowed dir are accepted."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a test log file
            log_file = Path(tmpdir) / "test.log"
            log_file.write_text("test log content")

            validator = PathValidator(tmpdir)
            validated = validator.validate_log_path(str(log_file))

            assert validated == log_file.resolve()

    def test_path_validator_rejects_non_log_files(self):
        """Test that non-log files are rejected."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a non-log file
            bad_file = Path(tmpdir) / "test.exe"
            bad_file.write_text("malicious")

            validator = PathValidator(tmpdir)

            with pytest.raises(ValueError, match="Invalid log file extension"):
                validator.validate_log_path(str(bad_file))


class TestAuthenticationEnforcement:
    """Test that authentication is enforced."""

    def test_create_project_requires_auth(self, client):
        """Test that creating project requires authentication."""
        response = client.post('/api/projects', json={'path': '/tmp'})
        assert response.status_code == 401

    def test_list_projects_requires_auth(self, client):
        """Test that listing projects requires authentication."""
        response = client.get('/api/projects')
        assert response.status_code == 401

    def test_get_project_requires_auth(self, client):
        """Test that getting project requires authentication."""
        response = client.get('/api/projects/test-123')
        assert response.status_code == 401

    def test_delete_project_requires_auth(self, client):
        """Test that deleting project requires authentication."""
        response = client.delete('/api/projects/test-123')
        assert response.status_code == 401

    def test_get_logs_requires_auth(self, client):
        """Test that getting logs requires authentication."""
        response = client.get('/api/projects/test-123/logs')
        assert response.status_code == 401

    def test_health_check_no_auth_required(self, client):
        """Test that health check doesn't require auth."""
        response = client.get('/api/health')
        assert response.status_code == 200

    def test_valid_api_key_grants_access(self, client, auth_headers, mock_data_store):
        """Test that valid API key grants access."""
        mock_data_store.list_projects.return_value = []

        response = client.get('/api/projects', headers=auth_headers)
        assert response.status_code == 200

    def test_invalid_api_key_denies_access(self, client, mock_data_store):
        """Test that invalid API key denies access."""
        response = client.get('/api/projects',
            headers={'X-API-Key': 'wrong-key'}
        )
        assert response.status_code == 401


class TestInputValidation:
    """Test input validation."""

    def test_validate_max_turns_bounds_checking(self, client, auth_headers):
        """Test that max_turns is validated with bounds."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Test too low
            response = client.post('/api/projects',
                json={'path': tmpdir, 'max_turns': 0},
                headers=auth_headers
            )
            assert response.status_code == 400

            # Test too high
            response = client.post('/api/projects',
                json={'path': tmpdir, 'max_turns': 10000},
                headers=auth_headers
            )
            assert response.status_code == 400

    def test_validate_max_turns_type_checking(self):
        """Test that max_turns type is validated."""
        with pytest.raises(ValueError, match="must be an integer"):
            InputValidator.validate_max_turns("not a number")

    def test_validate_project_id_format(self):
        """Test that project ID format is validated."""
        # Valid UUID
        valid_id = "123e4567-e89b-12d3-a456-426614174000"
        assert InputValidator.validate_project_id(valid_id) == valid_id

        # Invalid formats
        with pytest.raises(ValueError, match="Invalid project ID format"):
            InputValidator.validate_project_id("not-a-uuid")

        with pytest.raises(ValueError, match="Invalid project ID format"):
            InputValidator.validate_project_id("123")


class TestSecurityHeaders:
    """Test security headers are present."""

    def test_csp_header_present(self, client):
        """Test that Content-Security-Policy header is set."""
        response = client.get('/')
        assert 'Content-Security-Policy' in response.headers

    def test_xss_protection_header_present(self, client):
        """Test that X-XSS-Protection header is set."""
        response = client.get('/')
        assert 'X-XSS-Protection' in response.headers
        assert response.headers['X-XSS-Protection'] == '1; mode=block'

    def test_frame_options_header_present(self, client):
        """Test that X-Frame-Options header is set."""
        response = client.get('/')
        assert 'X-Frame-Options' in response.headers
        assert response.headers['X-Frame-Options'] == 'DENY'

    def test_content_type_options_header_present(self, client):
        """Test that X-Content-Type-Options header is set."""
        response = client.get('/')
        assert 'X-Content-Type-Options' in response.headers
        assert response.headers['X-Content-Type-Options'] == 'nosniff'

    def test_referrer_policy_header_present(self, client):
        """Test that Referrer-Policy header is set."""
        response = client.get('/')
        assert 'Referrer-Policy' in response.headers


class TestErrorMessageSanitization:
    """Test that error messages don't leak sensitive information."""

    def test_internal_errors_sanitized(self, client, auth_headers, mock_data_store):
        """Test that internal errors return generic messages."""
        mock_data_store.list_projects.side_effect = Exception("Internal database path: /secret/db.json")

        response = client.get('/api/projects', headers=auth_headers)

        assert response.status_code == 500
        data = json.loads(response.data)

        # Should NOT contain the internal path
        assert '/secret/db.json' not in data['error']
        # Should be generic
        assert data['error'] == 'Failed to list projects'


class TestAPIKeyGeneration:
    """Test API key generation."""

    def test_generate_api_key_length(self):
        """Test that generated API keys are sufficiently long."""
        key = APIKeyAuth.generate_api_key()
        assert len(key) >= 32

    def test_generate_api_key_uniqueness(self):
        """Test that generated API keys are unique."""
        keys = [APIKeyAuth.generate_api_key() for _ in range(100)]
        assert len(set(keys)) == 100


class TestFileSizeLimits:
    """Test file size limits for DoS prevention."""

    def test_large_log_file_handled(self, client, auth_headers, mock_data_store):
        """Test that large log files are handled appropriately."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create large log file (15MB - over the 10MB limit)
            log_file = Path(tmpdir) / "large.log"
            with open(log_file, 'w') as f:
                f.write("X" * (15 * 1024 * 1024))

            mock_project = {
                'id': 'test-123',
                'log_path': str(log_file)
            }
            mock_data_store.get_project.return_value = mock_project

            response = client.get('/api/projects/test-123/logs', headers=auth_headers)

            # Should succeed but return truncated content
            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'logs' in data
            # Content should be less than original (truncated)
            assert len(data['logs']) < 15 * 1024 * 1024


class TestCORSConfiguration:
    """Test CORS configuration."""

    def test_cors_not_wildcard(self, client):
        """Test that CORS doesn't allow wildcard origins."""
        response = client.options('/api/projects',
            headers={'Origin': 'http://evil.com'}
        )

        # Should not have wildcard
        if 'Access-Control-Allow-Origin' in response.headers:
            assert response.headers['Access-Control-Allow-Origin'] != '*'
