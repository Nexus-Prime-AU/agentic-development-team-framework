"""
Unit tests for orchestrator logging functionality.

Tests that orchestrator emits structured log markers correctly.
"""

import pytest
import re
from io import StringIO
from unittest.mock import Mock, patch, AsyncMock, MagicMock
import sys

from src.orchestrator import SDLCOrchestrator


@pytest.fixture
def temp_dir(tmp_path):
    """Create temporary directory structure."""
    requirements_dir = tmp_path / "requirements"
    requirements_dir.mkdir()

    # Create sample requirement file
    (requirements_dir / "1.txt").write_text("Title: Test Feature\n\nDescription: Test feature description")

    return tmp_path


@pytest.fixture
def mock_agent_configs():
    """Mock agent configuration functions."""
    with patch('src.orchestrator.get_product_specialist_config') as mock_ps, \
         patch('src.orchestrator.get_lead_developer_config') as mock_ld, \
         patch('src.orchestrator.get_developer_config') as mock_dev, \
         patch('src.orchestrator.get_code_reviewer_config') as mock_cr:

        mock_ps.return_value = {'model': 'test'}
        mock_ld.return_value = {'model': 'test'}
        mock_dev.return_value = {'model': 'test'}
        mock_cr.return_value = {'model': 'test'}

        yield {
            'ps': mock_ps,
            'ld': mock_ld,
            'dev': mock_dev,
            'cr': mock_cr
        }


@pytest.fixture
def mock_client():
    """Mock ClaudeSDKClient."""
    async def mock_receive():
        # Simulate receiving a message
        mock_message = Mock()
        mock_message.__class__.__name__ = 'AssistantMessage'

        mock_block = Mock()
        mock_block.__class__.__name__ = 'TextBlock'
        mock_block.text = "Test response"

        mock_message.content = [mock_block]

        yield mock_message

    client = AsyncMock()
    client.query = AsyncMock()
    client.receive_response = mock_receive
    client.__aenter__ = AsyncMock(return_value=client)
    client.__aexit__ = AsyncMock()

    return client


def capture_output(func):
    """Decorator to capture stdout."""
    async def wrapper(*args, **kwargs):
        old_stdout = sys.stdout
        sys.stdout = StringIO()
        try:
            result = await func(*args, **kwargs)
            output = sys.stdout.getvalue()
            sys.stdout = old_stdout
            return result, output
        except Exception as e:
            output = sys.stdout.getvalue()
            sys.stdout = old_stdout
            raise e
        finally:
            sys.stdout = old_stdout

    return wrapper


class TestOrchestratorInitialization:
    """Test orchestrator initialization with logging."""

    def test_init_with_turn_tracking(self, temp_dir):
        """Test that orchestrator initializes turn tracking."""
        orchestrator = SDLCOrchestrator(str(temp_dir))
        assert orchestrator.turns_used == 0


class TestStructuredLogging:
    """Test structured logging markers."""

    @pytest.mark.asyncio
    async def test_run_sdlc_emits_status_marker(self, temp_dir, mock_agent_configs):
        """Test that run_sdlc emits [STATUS] marker at start."""
        orchestrator = SDLCOrchestrator(str(temp_dir), use_git=False)

        with patch('src.orchestrator.ClaudeSDKClient') as mock_client_class:
            mock_client = AsyncMock()
            mock_client.query = AsyncMock()
            mock_client.receive_response = AsyncMock(return_value=iter([]))
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock()
            mock_client_class.return_value = mock_client

            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                await orchestrator.run_sdlc("1")
            except Exception:
                pass  # May fail due to mocking, we just need output

            output = sys.stdout.getvalue()
            sys.stdout = old_stdout

            assert '[STATUS] Starting SDLC for issue #1' in output

    @pytest.mark.asyncio
    async def test_run_sdlc_emits_phase_markers(self, temp_dir, mock_agent_configs):
        """Test that run_sdlc emits [PHASE] markers."""
        orchestrator = SDLCOrchestrator(str(temp_dir), use_git=False)

        with patch('src.orchestrator.ClaudeSDKClient') as mock_client_class:
            mock_client = AsyncMock()
            mock_client.query = AsyncMock()
            mock_client.receive_response = AsyncMock(return_value=iter([]))
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock()
            mock_client_class.return_value = mock_client

            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                await orchestrator.run_sdlc("1")
            except Exception:
                pass

            output = sys.stdout.getvalue()
            sys.stdout = old_stdout

            # Check for phase markers
            assert '[PHASE] Requirements' in output
            assert '[PHASE] Planning' in output
            assert '[PHASE] Development' in output
            assert '[PHASE] Complete' in output

    @pytest.mark.asyncio
    async def test_run_sdlc_emits_agent_markers(self, temp_dir, mock_agent_configs):
        """Test that run_sdlc emits [AGENT] markers."""
        orchestrator = SDLCOrchestrator(str(temp_dir), use_git=False)

        with patch('src.orchestrator.ClaudeSDKClient') as mock_client_class:
            mock_client = AsyncMock()
            mock_client.query = AsyncMock()
            mock_client.receive_response = AsyncMock(return_value=iter([]))
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock()
            mock_client_class.return_value = mock_client

            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                await orchestrator.run_sdlc("1")
            except Exception:
                pass

            output = sys.stdout.getvalue()
            sys.stdout = old_stdout

            # Check for agent markers
            assert '[AGENT] Tanya' in output
            assert '[AGENT] Cowboy' in output
            assert '[AGENT] Developer' in output

    @pytest.mark.asyncio
    async def test_run_sdlc_emits_timing_markers(self, temp_dir, mock_agent_configs):
        """Test that run_sdlc emits [TIMING] markers."""
        orchestrator = SDLCOrchestrator(str(temp_dir), use_git=False)

        with patch('src.orchestrator.ClaudeSDKClient') as mock_client_class:
            mock_client = AsyncMock()
            mock_client.query = AsyncMock()
            mock_client.receive_response = AsyncMock(return_value=iter([]))
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock()
            mock_client_class.return_value = mock_client

            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                await orchestrator.run_sdlc("1")
            except Exception:
                pass

            output = sys.stdout.getvalue()
            sys.stdout = old_stdout

            # Check for timing markers with correct format
            assert re.search(r'\[TIMING\] agent=Tanya task="Create PRD" duration_ms=\d+', output)
            assert re.search(r'\[TIMING\] agent=Cowboy task="Create engineering tasks" duration_ms=\d+', output)
            assert re.search(r'\[TIMING\] agent=Developer task="Implement code" duration_ms=\d+', output)

    @pytest.mark.asyncio
    async def test_run_sdlc_emits_turns_marker(self, temp_dir, mock_agent_configs):
        """Test that run_sdlc emits [TURNS] marker."""
        orchestrator = SDLCOrchestrator(str(temp_dir), use_git=False, max_turns=200)

        with patch('src.orchestrator.ClaudeSDKClient') as mock_client_class:
            mock_client = AsyncMock()
            mock_client.query = AsyncMock()
            mock_client.receive_response = AsyncMock(return_value=iter([]))
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock()
            mock_client_class.return_value = mock_client

            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                await orchestrator.run_sdlc("1")
            except Exception:
                pass

            output = sys.stdout.getvalue()
            sys.stdout = old_stdout

            # Check for turns marker with correct format
            assert re.search(r'\[TURNS\] used=\d+ allocated=200', output)

    @pytest.mark.asyncio
    async def test_run_sdlc_emits_complete_marker(self, temp_dir, mock_agent_configs):
        """Test that run_sdlc emits [COMPLETE] marker on success."""
        orchestrator = SDLCOrchestrator(str(temp_dir), use_git=False)

        with patch('src.orchestrator.ClaudeSDKClient') as mock_client_class:
            mock_client = AsyncMock()
            mock_client.query = AsyncMock()
            mock_client.receive_response = AsyncMock(return_value=iter([]))
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock()
            mock_client_class.return_value = mock_client

            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                await orchestrator.run_sdlc("1")
            except Exception:
                pass

            output = sys.stdout.getvalue()
            sys.stdout = old_stdout

            # Check for complete marker
            assert '[COMPLETE] SDLC finished successfully' in output

    @pytest.mark.asyncio
    async def test_run_sdlc_emits_error_marker_on_failure(self, temp_dir, mock_agent_configs):
        """Test that run_sdlc emits [ERROR] marker on failure."""
        orchestrator = SDLCOrchestrator(str(temp_dir), use_git=False)

        with patch('src.orchestrator.ClaudeSDKClient') as mock_client_class:
            mock_client = AsyncMock()
            mock_client.query = AsyncMock(side_effect=RuntimeError("Test error"))
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock()
            mock_client_class.return_value = mock_client

            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                await orchestrator.run_sdlc("1")
            except Exception:
                pass

            output = sys.stdout.getvalue()
            sys.stdout = old_stdout

            # Check for error marker
            assert '[ERROR] SDLC Failed: Test error' in output


class TestGitCodeReviewLogging:
    """Test code review phase logging when git is enabled."""

    @pytest.mark.asyncio
    async def test_run_sdlc_with_git_emits_review_phase(self, temp_dir, mock_agent_configs):
        """Test that code review phase markers are emitted when git enabled."""
        orchestrator = SDLCOrchestrator(str(temp_dir), use_git=True)

        with patch('src.orchestrator.ClaudeSDKClient') as mock_client_class:
            mock_client = AsyncMock()
            mock_client.query = AsyncMock()
            mock_client.receive_response = AsyncMock(return_value=iter([]))
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock()
            mock_client_class.return_value = mock_client

            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                await orchestrator.run_sdlc("1")
            except Exception:
                pass

            output = sys.stdout.getvalue()
            sys.stdout = old_stdout

            # Check for review phase markers
            assert '[PHASE] Review' in output
            assert '[AGENT] Colin' in output
            assert re.search(r'\[TIMING\] agent=Colin task="Code review" duration_ms=\d+', output)

    @pytest.mark.asyncio
    async def test_run_sdlc_without_git_skips_review_phase(self, temp_dir, mock_agent_configs):
        """Test that code review phase is skipped when git disabled."""
        orchestrator = SDLCOrchestrator(str(temp_dir), use_git=False)

        with patch('src.orchestrator.ClaudeSDKClient') as mock_client_class:
            mock_client = AsyncMock()
            mock_client.query = AsyncMock()
            mock_client.receive_response = AsyncMock(return_value=iter([]))
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock()
            mock_client_class.return_value = mock_client

            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                await orchestrator.run_sdlc("1")
            except Exception:
                pass

            output = sys.stdout.getvalue()
            sys.stdout = old_stdout

            # Should not have review phase
            assert '[PHASE] Review' not in output
            assert '[AGENT] Colin' not in output
            # But should have status message
            assert '[STATUS] Skipping code review (git disabled)' in output


class TestTurnTracking:
    """Test turn tracking functionality."""

    @pytest.mark.asyncio
    async def test_turn_tracking_counts_messages(self, temp_dir, mock_agent_configs):
        """Test that turn tracking counts assistant messages."""
        orchestrator = SDLCOrchestrator(str(temp_dir), use_git=False)

        # Create mock messages
        async def mock_receive():
            for i in range(5):
                from claude_agent_sdk import AssistantMessage, TextBlock
                msg = Mock(spec=AssistantMessage)
                msg.content = [Mock(spec=TextBlock, text=f"Response {i}")]
                yield msg

        with patch('src.orchestrator.ClaudeSDKClient') as mock_client_class:
            mock_client = AsyncMock()
            mock_client.query = AsyncMock()
            mock_client.receive_response = mock_receive
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock()
            mock_client_class.return_value = mock_client

            # Mock isinstance checks
            with patch('src.orchestrator.isinstance') as mock_isinstance:
                def isinstance_side_effect(obj, cls):
                    if cls.__name__ == 'AssistantMessage':
                        return True
                    if cls.__name__ == 'TextBlock':
                        return hasattr(obj, 'text')
                    return False

                mock_isinstance.side_effect = isinstance_side_effect

                old_stdout = sys.stdout
                sys.stdout = StringIO()

                try:
                    await orchestrator._phase_implement_code("1")
                except Exception:
                    pass

                sys.stdout = old_stdout

                # Should have tracked 5 turns
                assert orchestrator.turns_used == 5

    @pytest.mark.asyncio
    async def test_turn_tracking_logs_every_10_turns(self, temp_dir, mock_agent_configs):
        """Test that turn usage is logged every 10 turns."""
        orchestrator = SDLCOrchestrator(str(temp_dir), use_git=False, max_turns=100)

        # Create 25 mock messages
        async def mock_receive():
            for i in range(25):
                from claude_agent_sdk import AssistantMessage, TextBlock
                msg = Mock(spec=AssistantMessage)
                msg.content = [Mock(spec=TextBlock, text=f"Response {i}")]
                yield msg

        with patch('src.orchestrator.ClaudeSDKClient') as mock_client_class:
            mock_client = AsyncMock()
            mock_client.query = AsyncMock()
            mock_client.receive_response = mock_receive
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock()
            mock_client_class.return_value = mock_client

            with patch('src.orchestrator.isinstance') as mock_isinstance:
                def isinstance_side_effect(obj, cls):
                    if cls.__name__ == 'AssistantMessage':
                        return True
                    if cls.__name__ == 'TextBlock':
                        return hasattr(obj, 'text')
                    return False

                mock_isinstance.side_effect = isinstance_side_effect

                old_stdout = sys.stdout
                sys.stdout = StringIO()

                try:
                    await orchestrator._phase_implement_code("1")
                except Exception:
                    pass

                output = sys.stdout.getvalue()
                sys.stdout = old_stdout

                # Should have logged at turn 10 and 20
                assert '[TURNS] used=10 allocated=100' in output
                assert '[TURNS] used=20 allocated=100' in output


class TestTimingAccuracy:
    """Test timing measurement accuracy."""

    @pytest.mark.asyncio
    async def test_timing_is_in_milliseconds(self, temp_dir, mock_agent_configs):
        """Test that timing measurements are in milliseconds."""
        import asyncio

        orchestrator = SDLCOrchestrator(str(temp_dir), use_git=False)

        # Create mock that takes some time
        async def mock_receive():
            await asyncio.sleep(0.1)  # 100ms
            return iter([])

        with patch('src.orchestrator.ClaudeSDKClient') as mock_client_class:
            mock_client = AsyncMock()
            mock_client.query = AsyncMock()
            mock_client.receive_response = mock_receive
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock()
            mock_client_class.return_value = mock_client

            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                await orchestrator._phase_create_prd("1")
            except Exception:
                pass

            output = sys.stdout.getvalue()
            sys.stdout = old_stdout

            # Extract duration from timing marker
            match = re.search(r'duration_ms=(\d+)', output)
            if match:
                duration = int(match.group(1))
                # Should be at least 100ms
                assert duration >= 100


class TestLogMarkerFormat:
    """Test that log markers follow correct format."""

    @pytest.mark.asyncio
    async def test_phase_marker_format(self, temp_dir, mock_agent_configs):
        """Test [PHASE] marker format."""
        orchestrator = SDLCOrchestrator(str(temp_dir), use_git=False)

        with patch('src.orchestrator.ClaudeSDKClient') as mock_client_class:
            mock_client = AsyncMock()
            mock_client.query = AsyncMock()
            mock_client.receive_response = AsyncMock(return_value=iter([]))
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock()
            mock_client_class.return_value = mock_client

            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                await orchestrator.run_sdlc("1")
            except Exception:
                pass

            output = sys.stdout.getvalue()
            sys.stdout = old_stdout

            # Verify phase marker format: [PHASE] Name
            assert re.search(r'\[PHASE\] \w+', output)

    @pytest.mark.asyncio
    async def test_agent_marker_format(self, temp_dir, mock_agent_configs):
        """Test [AGENT] marker format."""
        orchestrator = SDLCOrchestrator(str(temp_dir), use_git=False)

        with patch('src.orchestrator.ClaudeSDKClient') as mock_client_class:
            mock_client = AsyncMock()
            mock_client.query = AsyncMock()
            mock_client.receive_response = AsyncMock(return_value=iter([]))
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock()
            mock_client_class.return_value = mock_client

            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                await orchestrator.run_sdlc("1")
            except Exception:
                pass

            output = sys.stdout.getvalue()
            sys.stdout = old_stdout

            # Verify agent marker format: [AGENT] Name
            assert re.search(r'\[AGENT\] \w+', output)

    @pytest.mark.asyncio
    async def test_timing_marker_format(self, temp_dir, mock_agent_configs):
        """Test [TIMING] marker format."""
        orchestrator = SDLCOrchestrator(str(temp_dir), use_git=False)

        with patch('src.orchestrator.ClaudeSDKClient') as mock_client_class:
            mock_client = AsyncMock()
            mock_client.query = AsyncMock()
            mock_client.receive_response = AsyncMock(return_value=iter([]))
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock()
            mock_client_class.return_value = mock_client

            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                await orchestrator.run_sdlc("1")
            except Exception:
                pass

            output = sys.stdout.getvalue()
            sys.stdout = old_stdout

            # Verify timing marker format: [TIMING] agent=Name task="Description" duration_ms=123
            pattern = r'\[TIMING\] agent=\w+ task="[^"]+" duration_ms=\d+'
            assert re.search(pattern, output)

    @pytest.mark.asyncio
    async def test_turns_marker_format(self, temp_dir, mock_agent_configs):
        """Test [TURNS] marker format."""
        orchestrator = SDLCOrchestrator(str(temp_dir), use_git=False)

        with patch('src.orchestrator.ClaudeSDKClient') as mock_client_class:
            mock_client = AsyncMock()
            mock_client.query = AsyncMock()
            mock_client.receive_response = AsyncMock(return_value=iter([]))
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock()
            mock_client_class.return_value = mock_client

            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                await orchestrator.run_sdlc("1")
            except Exception:
                pass

            output = sys.stdout.getvalue()
            sys.stdout = old_stdout

            # Verify turns marker format: [TURNS] used=123 allocated=456
            pattern = r'\[TURNS\] used=\d+ allocated=\d+'
            assert re.search(pattern, output)


class TestBackwardCompatibility:
    """Test that structured logging doesn't break existing functionality."""

    @pytest.mark.asyncio
    async def test_orchestrator_still_prints_readable_output(self, temp_dir, mock_agent_configs):
        """Test that human-readable output is still present."""
        orchestrator = SDLCOrchestrator(str(temp_dir), use_git=False)

        with patch('src.orchestrator.ClaudeSDKClient') as mock_client_class:
            mock_client = AsyncMock()
            mock_client.query = AsyncMock()
            mock_client.receive_response = AsyncMock(return_value=iter([]))
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock()
            mock_client_class.return_value = mock_client

            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                await orchestrator.run_sdlc("1")
            except Exception:
                pass

            output = sys.stdout.getvalue()
            sys.stdout = old_stdout

            # Should still have human-readable messages
            assert 'Product Specialist (Tanya) - Creating PRD...' in output
            assert 'Lead Developer (Cowboy) - Creating engineering tasks...' in output
            assert 'Developer - Implementing code...' in output

    @pytest.mark.asyncio
    async def test_orchestrator_creates_expected_directories(self, temp_dir, mock_agent_configs):
        """Test that directory creation still works."""
        orchestrator = SDLCOrchestrator(str(temp_dir))

        assert orchestrator.issues_dir.exists()
        assert orchestrator.logs_dir.exists()
