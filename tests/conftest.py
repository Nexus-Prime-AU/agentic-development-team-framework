"""
Pytest Configuration and Shared Fixtures

This module provides shared test fixtures and configuration for all test modules.
"""
import pytest
import tempfile
import shutil
from pathlib import Path
from typing import Generator
from unittest.mock import Mock, AsyncMock
import json


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for tests"""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    shutil.rmtree(temp_path, ignore_errors=True)


@pytest.fixture
def test_requirements_dir(temp_dir: Path) -> Path:
    """Create a temporary requirements directory"""
    req_dir = temp_dir / "requirements"
    req_dir.mkdir(parents=True, exist_ok=True)
    return req_dir


@pytest.fixture
def test_context_storage(temp_dir: Path) -> Path:
    """Create a temporary context storage directory"""
    ctx_dir = temp_dir / "context_storage"
    ctx_dir.mkdir(parents=True, exist_ok=True)
    return ctx_dir


@pytest.fixture
def test_logs_dir(temp_dir: Path) -> Path:
    """Create a temporary logs directory"""
    logs_dir = temp_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    return logs_dir


@pytest.fixture
def test_screenshots_dir(temp_dir: Path) -> Path:
    """Create a temporary screenshots directory"""
    screenshots_dir = temp_dir / "screenshots"
    screenshots_dir.mkdir(parents=True, exist_ok=True)
    return screenshots_dir


@pytest.fixture
def test_issues_dir(temp_dir: Path) -> Path:
    """Create a temporary issues directory"""
    issues_dir = temp_dir / "issues"
    issues_dir.mkdir(parents=True, exist_ok=True)
    return issues_dir


@pytest.fixture
def sample_requirements_file(test_requirements_dir: Path) -> Path:
    """Create a sample requirements file"""
    content = """
# Test Requirements - Issue #001

## Description
Test feature implementation for autonomous SDLC framework testing.

## Success Criteria
1. All unit tests pass
2. All integration tests pass
3. Code coverage >= 80%
4. Security tests verify all fixes work
5. No flakiness in tests

## Details
This is a test requirements file to validate the framework.
"""
    file_path = test_requirements_dir / "001.txt"
    file_path.write_text(content)
    return file_path


@pytest.fixture
def sample_config_data() -> dict:
    """Sample configuration data"""
    return {
        "framework": {
            "working_directory": "/tmp/test-sdlc",
            "process_limit": 10,
            "timeout_minutes": 60
        },
        "git": {
            "repository_path": "/tmp/test-repo",
            "default_branch": "main",
            "commit_message_template": "[{issue_number}] {description}"
        },
        "agents": {
            "agent_directory": "/tmp/agents"
        },
        "logging": {
            "level": "DEBUG",
            "format": "json"
        },
        "notifications": {
            "enabled": True,
            "channels": ["file"]
        },
        "rate_limiting": {
            "requests_per_minute": 50,
            "requests_per_hour": 3000
        },
        "sdlc_phases": [
            "prd_generation",
            "task_planning",
            "implementation",
            "code_review",
            "testing",
            "qa_validation"
        ]
    }


@pytest.fixture
def sample_agent_definition() -> str:
    """Sample agent markdown definition"""
    return """
# Test Agent

## Role
Test Agent for automated testing

## Capabilities
- Run tests
- Generate reports
- Validate functionality

## Tools
- pytest
- coverage
- screenshot capture
"""


@pytest.fixture
def mock_anthropic_client() -> AsyncMock:
    """Mock Anthropic API client"""
    client = AsyncMock()

    # Mock messages.create response
    mock_message = Mock()
    mock_message.content = [Mock(text="Test response from mock API")]
    mock_message.id = "msg_test123"
    mock_message.model = "claude-3-sonnet-20240229"
    mock_message.role = "assistant"
    mock_message.stop_reason = "end_turn"

    client.messages.create = AsyncMock(return_value=mock_message)

    return client


@pytest.fixture
def sample_git_repo(temp_dir: Path) -> Path:
    """Create a sample git repository for testing"""
    repo_dir = temp_dir / "test-repo"
    repo_dir.mkdir(parents=True, exist_ok=True)

    # Initialize git repo (we won't actually use git commands in tests)
    # This is just a directory structure for testing
    (repo_dir / ".git").mkdir()
    (repo_dir / "src").mkdir()
    (repo_dir / "tests").mkdir()

    return repo_dir


@pytest.fixture
def sample_message() -> dict:
    """Sample message for message bus testing"""
    return {
        "message_id": "msg-001",
        "timestamp": "2025-10-05T10:00:00Z",
        "sender_agent": "test-agent",
        "receiver_agent": "target-agent",
        "message_type": "task_assignment",
        "payload": {
            "task": "test_task",
            "data": "test_data"
        },
        "correlation_id": "process-001"
    }


@pytest.fixture
def sample_state_package() -> dict:
    """Sample state transfer package"""
    return {
        "transfer_id": "transfer-001",
        "from_phase": "prd_generation",
        "to_phase": "task_planning",
        "artifacts": [
            "/issues/issue-001/PRD.md"
        ],
        "context_summary": "PRD completed successfully",
        "success_criteria": [
            "PRD document exists",
            "All sections complete"
        ],
        "metadata": {
            "issue_number": "001",
            "timestamp": "2025-10-05T10:00:00Z"
        }
    }


@pytest.fixture
def sample_context_data() -> dict:
    """Sample agent context data"""
    return {
        "agent_name": "test-agent",
        "process_id": "001",
        "current_task": {
            "task_id": "TASK-001",
            "description": "Test task",
            "status": "in_progress"
        },
        "context_history": [
            "Started task at 2025-10-05T10:00:00Z",
            "Processing requirements"
        ],
        "token_count": 1500,
        "last_updated": "2025-10-05T10:05:00Z"
    }


@pytest.fixture(autouse=True)
def cleanup_after_test():
    """Cleanup after each test"""
    yield
    # Cleanup code runs after test
    pass


# Markers for test categorization
def pytest_configure(config):
    """Configure custom pytest markers"""
    config.addinivalue_line(
        "markers", "security: marks tests as security tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "e2e: marks tests as end-to-end tests"
    )
    config.addinivalue_line(
        "markers", "slow: marks tests as slow running"
    )
