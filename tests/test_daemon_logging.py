"""
Test suite for daemon mode logging functionality.

This module tests that:
1. Daemon mode enables stdout logging
2. Non-daemon mode uses file logging
3. Log output is captured correctly
4. All agent outputs are logged
"""

import os
import sys
import subprocess
import tempfile
import pytest
from pathlib import Path


@pytest.fixture
def temp_project_dir():
    """Create a temporary project directory with requirements."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = Path(tmpdir)

        # Create required directories
        (project_dir / "requirements").mkdir()
        (project_dir / "issues").mkdir()
        (project_dir / "logs").mkdir()

        # Create a simple requirements file
        req_file = project_dir / "requirements" / "test.txt"
        req_file.write_text("""Title: Test Logging
Description: This is a test requirement for logging verification.

Success Criteria:
- Test passes
""")

        yield project_dir


def test_daemon_mode_uses_stdout(temp_project_dir):
    """
    Test that --daemon flag enables stdout logging.

    This test verifies that when run_sdlc.py is invoked with --daemon,
    it writes logs to stdout instead of files.
    """
    # Get path to run_sdlc.py
    script_path = Path(__file__).parent.parent / "run_sdlc.py"

    # Set API key (use test key or skip if not available)
    env = os.environ.copy()
    if 'ANTHROPIC_API_KEY' not in env:
        pytest.skip("ANTHROPIC_API_KEY not set")

    # Run with --daemon flag
    result = subprocess.run(
        [
            sys.executable,
            str(script_path),
            '--project-path', str(temp_project_dir),
            '--daemon',
            '--max-turns', '1'  # Minimal turns for testing
        ],
        capture_output=True,
        text=True,
        timeout=60,  # 60 second timeout
        env=env
    )

    # Should have stdout output
    assert len(result.stdout) > 0, "Daemon mode should produce stdout output"

    # Should contain logging markers
    assert "SDLC Process Starting" in result.stdout or "Daemon mode enabled" in result.stdout, \
        "Stdout should contain expected log messages"

    # Should not have stderr errors (warnings are OK)
    # Note: Some libraries may write to stderr, so we only check for critical errors
    if result.returncode != 0:
        # If process failed, stderr should explain why
        assert len(result.stderr) > 0, "Failed process should have error output"


def test_non_daemon_mode_uses_files(temp_project_dir):
    """
    Test that default mode uses file logging.

    This test verifies that when run_sdlc.py is invoked without --daemon,
    it creates log files instead of only writing to stdout.
    """
    # Get path to run_sdlc.py
    script_path = Path(__file__).parent.parent / "run_sdlc.py"

    # Set API key
    env = os.environ.copy()
    if 'ANTHROPIC_API_KEY' not in env:
        pytest.skip("ANTHROPIC_API_KEY not set")

    # Ensure log directory exists
    log_dir = Path(__file__).parent.parent / "logs"
    log_dir.mkdir(exist_ok=True)

    # Run without --daemon
    result = subprocess.run(
        [
            sys.executable,
            str(script_path),
            '--project-path', str(temp_project_dir),
            '--max-turns', '1'
        ],
        capture_output=True,
        text=True,
        timeout=60,
        env=env
    )

    # Check that log file was created
    log_file = log_dir / "SDLCManager.log"
    assert log_file.exists(), "Non-daemon mode should create log file"

    # Log file should have content
    if log_file.exists():
        content = log_file.read_text()
        # Should contain some logging output
        assert len(content) > 0, "Log file should not be empty"


def test_daemon_mode_log_format():
    """
    Test that daemon mode logging has correct format.

    Verifies that log output includes:
    - Timestamps
    - Log levels
    - Module names
    - Messages
    """
    # Get path to run_sdlc.py
    script_path = Path(__file__).parent.parent / "run_sdlc.py"

    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = Path(tmpdir)
        (project_dir / "requirements").mkdir()
        (project_dir / "issues").mkdir()
        (project_dir / "logs").mkdir()

        # Create minimal requirements
        req_file = project_dir / "requirements" / "format-test.txt"
        req_file.write_text("Title: Format Test\nDescription: Test log format\n")

        env = os.environ.copy()
        if 'ANTHROPIC_API_KEY' not in env:
            pytest.skip("ANTHROPIC_API_KEY not set")

        # Run in daemon mode
        result = subprocess.run(
            [
                sys.executable,
                str(script_path),
                '--project-path', str(project_dir),
                '--daemon',
                '--max-turns', '1'
            ],
            capture_output=True,
            text=True,
            timeout=60,
            env=env
        )

        # Check log format
        lines = result.stdout.split('\n')

        # Should have at least one properly formatted line
        formatted_lines = [
            line for line in lines
            if ' - ' in line and any(level in line for level in ['INFO', 'WARNING', 'ERROR'])
        ]

        assert len(formatted_lines) > 0, "Should have properly formatted log lines"

        # Check that timestamp exists (YYYY-MM-DD HH:MM:SS format)
        first_log = formatted_lines[0]
        assert first_log[0:4].isdigit(), "Should start with year"
        assert '-' in first_log[:10], "Should have date separators"


def test_logging_capture_verification():
    """
    Test that logging configuration works correctly.

    This is a unit test that verifies the logging setup function
    without running the full SDLC process.
    """
    # Import the setup_logging function
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from run_sdlc import setup_logging

    import logging

    # Test daemon mode
    logger = setup_logging(daemon_mode=True)

    # Should have stdout handler
    root_logger = logging.getLogger()
    handlers = root_logger.handlers

    assert len(handlers) > 0, "Should have at least one handler"

    # Find StreamHandler
    stream_handlers = [h for h in handlers if isinstance(h, logging.StreamHandler)]
    assert len(stream_handlers) > 0, "Should have StreamHandler in daemon mode"

    # Verify it writes to stdout
    stdout_handlers = [
        h for h in stream_handlers
        if hasattr(h, 'stream') and h.stream == sys.stdout
    ]
    assert len(stdout_handlers) > 0, "Should have handler writing to stdout"


def test_process_manager_integration():
    """
    Test that ProcessManager correctly captures daemon mode output.

    This test simulates what the web server does when starting a process.
    """
    script_path = Path(__file__).parent.parent / "run_sdlc.py"

    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = Path(tmpdir)
        (project_dir / "requirements").mkdir()
        (project_dir / "issues").mkdir()
        (project_dir / "logs").mkdir()

        req_file = project_dir / "requirements" / "integration-test.txt"
        req_file.write_text("Title: Integration Test\nDescription: Test PM integration\n")

        # Create log file (simulating ProcessManager)
        log_file = Path(tmpdir) / "test_process.log"

        env = os.environ.copy()
        if 'ANTHROPIC_API_KEY' not in env:
            pytest.skip("ANTHROPIC_API_KEY not set")

        # Start process with stdout redirect to log file
        with open(log_file, 'w') as f:
            process = subprocess.Popen(
                [
                    sys.executable,
                    str(script_path),
                    '--project-path', str(project_dir),
                    '--daemon',
                    '--max-turns', '1'
                ],
                stdout=f,
                stderr=subprocess.STDOUT,
                env=env
            )

            # Wait for process (with timeout)
            try:
                process.wait(timeout=60)
            except subprocess.TimeoutExpired:
                process.kill()
                pytest.fail("Process timed out")

        # Verify log file has content
        assert log_file.exists(), "Log file should be created"

        log_content = log_file.read_text()
        assert len(log_content) > 0, "Log file should not be empty (0 bytes)"

        # Should contain expected log markers
        assert "SDLC" in log_content or "Daemon mode" in log_content, \
            "Log should contain SDLC process output"


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v"])
