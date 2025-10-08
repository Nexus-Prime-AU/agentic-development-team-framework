"""
Test Error Handling System

Demonstrates error detection, classification, recovery, and feedback loops.
"""

import pytest
import asyncio
from pathlib import Path
import tempfile
import shutil

from src.error_handling.error_detector import (
    ErrorDetector,
    ErrorSeverity,
    ErrorType
)
from src.error_handling.recovery_strategies import (
    RecoveryHandler,
    RecoveryAction,
    RetryStrategy,
    ExponentialBackoffStrategy
)
from src.error_handling.feedback_loop import FeedbackLoop
from src.utils.rate_limiter import RateLimiter, RateLimitConfig
from src.monitoring.metrics_collector import MetricsCollector


class TestErrorDetection:
    """Test error detection and classification"""

    def setup_method(self):
        """Set up test fixtures"""
        self.detector = ErrorDetector()

    def test_api_error_classification(self):
        """Test API error classification"""
        # Simulate API error
        error = Exception("Anthropic API error: Service unavailable")

        classified = self.detector.detect_and_classify(
            exception=error,
            phase="prd_generation",
            agent_name="product_specialist",
            process_id="TEST-001"
        )

        assert classified.classification.error_type == ErrorType.API_ERROR
        assert classified.classification.severity == ErrorSeverity.HIGH
        assert classified.classification.is_transient is True
        assert classified.classification.is_recoverable is True
        assert classified.classification.auto_retry is True

    def test_rate_limit_classification(self):
        """Test rate limit error classification"""
        error = Exception("Rate limit exceeded for API")

        classified = self.detector.detect_and_classify(
            exception=error,
            phase="implementation",
            agent_name="developer",
            process_id="TEST-002"
        )

        assert classified.classification.error_type == ErrorType.RATE_LIMIT
        assert classified.classification.severity == ErrorSeverity.MEDIUM
        assert classified.classification.is_transient is True
        assert classified.classification.auto_retry is True

    def test_build_failure_classification(self):
        """Test build failure classification"""
        error = Exception("Build failed with compilation errors")

        classified = self.detector.detect_and_classify(
            exception=error,
            phase="implementation",
            agent_name="developer",
            process_id="TEST-003"
        )

        assert classified.classification.error_type == ErrorType.BUILD_FAILURE
        assert classified.classification.severity == ErrorSeverity.CRITICAL
        assert classified.classification.is_transient is False
        assert classified.classification.is_recoverable is False
        assert classified.classification.user_fixable is True

    def test_git_conflict_classification(self):
        """Test git conflict classification"""
        error = Exception("Git merge conflict detected")

        classified = self.detector.detect_and_classify(
            exception=error,
            phase="implementation",
            agent_name="developer",
            process_id="TEST-004"
        )

        assert classified.classification.error_type == ErrorType.GIT_CONFLICT
        assert classified.classification.severity == ErrorSeverity.HIGH
        assert classified.classification.user_fixable is True

    def test_should_pause_process(self):
        """Test process pause determination"""
        # Critical error should pause
        critical_error = Exception("Build failed")
        classified = self.detector.detect_and_classify(
            exception=critical_error,
            process_id="TEST-005"
        )

        should_pause = self.detector.should_pause_process(classified)
        assert should_pause is True

        # Recoverable error should not pause
        recoverable_error = Exception("API error")
        classified = self.detector.detect_and_classify(
            exception=recoverable_error,
            process_id="TEST-006"
        )

        should_pause = self.detector.should_pause_process(classified)
        assert should_pause is False

    def test_remediation_suggestions(self):
        """Test remediation suggestion generation"""
        error = Exception("Dependency not found: module 'xyz'")

        classified = self.detector.detect_and_classify(
            exception=error,
            process_id="TEST-007"
        )

        suggestion = self.detector.get_remediation_suggestion(classified)
        assert "dependency" in suggestion.lower() or "install" in suggestion.lower()


@pytest.mark.asyncio
class TestRecoveryStrategies:
    """Test recovery strategies"""

    def setup_method(self):
        """Set up test fixtures"""
        self.detector = ErrorDetector()
        self.handler = RecoveryHandler()

    async def test_simple_retry_success(self):
        """Test successful retry"""
        attempt_count = [0]

        async def flaky_operation():
            attempt_count[0] += 1
            if attempt_count[0] < 3:
                raise Exception("Temporary failure")
            return "Success"

        error = Exception("Temporary failure")
        classified = self.detector.detect_and_classify(
            exception=error,
            process_id="TEST-008"
        )

        # Override to allow retry
        classified.classification.auto_retry = True
        classified.classification.max_retries = 5

        result = await self.handler.handle_error(
            classified,
            flaky_operation
        )

        assert result.success is True
        assert result.error_resolved is True
        assert result.attempts >= 2

    async def test_retry_exhaustion(self):
        """Test retry exhaustion"""
        async def always_fail():
            raise Exception("Persistent failure")

        error = Exception("Persistent failure")
        classified = self.detector.detect_and_classify(
            exception=error,
            process_id="TEST-009"
        )

        # Set to retry
        classified.classification.auto_retry = True
        classified.classification.max_retries = 3

        result = await self.handler.handle_error(
            classified,
            always_fail
        )

        assert result.success is False
        assert result.attempts == 3

    async def test_exponential_backoff(self):
        """Test exponential backoff strategy"""
        strategy = ExponentialBackoffStrategy(
            base_delay=0.1,
            max_delay=1.0,
            backoff_factor=2.0
        )

        attempt_count = [0]
        start_times = []

        async def operation_with_timing():
            import time
            start_times.append(time.time())
            attempt_count[0] += 1
            if attempt_count[0] < 3:
                raise Exception("Rate limit")
            return "Success"

        error = Exception("Rate limit")
        classified = self.detector.detect_and_classify(
            exception=error,
            process_id="TEST-010"
        )

        result = await strategy.recover(
            classified,
            operation_with_timing,
            max_retries=5
        )

        assert result.success is True
        assert result.attempts >= 2

        # Verify backoff delays increased
        if len(start_times) >= 3:
            delay1 = start_times[1] - start_times[0]
            delay2 = start_times[2] - start_times[1]
            assert delay2 >= delay1  # Second delay should be longer

    async def test_non_recoverable_error_escalation(self):
        """Test escalation of non-recoverable errors"""
        error = Exception("Build failed with syntax errors")
        classified = self.detector.detect_and_classify(
            exception=error,
            process_id="TEST-011"
        )

        result = await self.handler.handle_error(classified)

        assert result.action_taken == RecoveryAction.ESCALATE
        assert result.success is False


class TestFeedbackLoop:
    """Test feedback loop mechanism"""

    def setup_method(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.detector = ErrorDetector()
        self.feedback_loop = FeedbackLoop(self.temp_dir)

    def teardown_method(self):
        """Clean up test fixtures"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_failure_report_creation(self):
        """Test failure report creation"""
        # Create a classified error
        error = Exception("Build failed: TypeScript compilation errors")
        classified = self.detector.detect_and_classify(
            exception=error,
            phase="implementation",
            agent_name="developer",
            process_id="TEST-012"
        )

        # Simulate recovery attempts
        from src.error_handling.recovery_strategies import RecoveryResult, RecoveryAction

        recovery_attempts = [
            RecoveryResult(
                success=False,
                action_taken=RecoveryAction.RETRY,
                attempts=3,
                error_resolved=False,
                message="Retries exhausted",
                metadata={}
            ),
            RecoveryResult(
                success=False,
                action_taken=RecoveryAction.ESCALATE,
                attempts=0,
                error_resolved=False,
                message="Escalated for manual intervention",
                metadata={}
            )
        ]

        # Create failure report
        report = self.feedback_loop.create_failure_report(
            classified_error=classified,
            recovery_attempts=recovery_attempts,
            process_id="TEST-012",
            phase="implementation",
            agent_name="developer"
        )

        # Verify report
        assert report.process_id == "TEST-012"
        assert report.phase == "implementation"
        assert report.process_aborted is True
        assert report.manual_intervention_required is True
        assert len(report.corrective_actions) > 0

        # Verify corrective actions generated
        code_fix_action = next(
            (a for a in report.corrective_actions if a.action_type == "code_fix"),
            None
        )
        assert code_fix_action is not None
        assert code_fix_action.priority == "high"

    def test_dependency_error_corrective_actions(self):
        """Test corrective actions for dependency errors"""
        error = Exception("Dependency error: module not found")
        classified = self.detector.detect_and_classify(
            exception=error,
            process_id="TEST-013"
        )

        from src.error_handling.recovery_strategies import RecoveryResult, RecoveryAction

        recovery_attempts = [
            RecoveryResult(
                success=False,
                action_taken=RecoveryAction.ESCALATE,
                attempts=0,
                error_resolved=False,
                message="Requires manual intervention",
                metadata={}
            )
        ]

        report = self.feedback_loop.create_failure_report(
            classified_error=classified,
            recovery_attempts=recovery_attempts,
            process_id="TEST-013"
        )

        # Check for dependency install action
        dep_action = next(
            (a for a in report.corrective_actions if a.action_type == "dependency_install"),
            None
        )
        assert dep_action is not None
        assert dep_action.automated is True

    def test_report_persistence(self):
        """Test report saving and loading"""
        error = Exception("Test error")
        classified = self.detector.detect_and_classify(
            exception=error,
            process_id="TEST-014"
        )

        from src.error_handling.recovery_strategies import RecoveryResult, RecoveryAction

        recovery_attempts = [
            RecoveryResult(
                success=False,
                action_taken=RecoveryAction.ESCALATE,
                attempts=0,
                error_resolved=False,
                message="Test",
                metadata={}
            )
        ]

        # Create and save report
        report = self.feedback_loop.create_failure_report(
            classified_error=classified,
            recovery_attempts=recovery_attempts,
            process_id="TEST-014"
        )

        # Load report
        loaded_report = self.feedback_loop.get_report(report.report_id)
        assert loaded_report is not None
        assert loaded_report.process_id == "TEST-014"


@pytest.mark.asyncio
class TestRateLimiter:
    """Test rate limiter"""

    async def test_basic_rate_limiting(self):
        """Test basic rate limiting"""
        config = RateLimitConfig(
            requests_per_minute=5,
            requests_per_hour=20,
            tokens_per_minute=100,
            tokens_per_hour=500
        )

        limiter = RateLimiter(config)

        # Make 5 requests quickly (should all succeed)
        for i in range(5):
            result = await limiter.acquire(tokens_needed=10)
            assert result['acquired'] is True
            assert result['wait_time'] == 0.0

        # 6th request should be rate limited
        result = await limiter.acquire(tokens_needed=10)
        assert result['acquired'] is True
        assert result['wait_time'] > 0.0

    async def test_token_budget_enforcement(self):
        """Test token budget enforcement"""
        config = RateLimitConfig(
            requests_per_minute=100,
            tokens_per_minute=50,
            enable_backoff=False
        )

        limiter = RateLimiter(config)

        # Request 40 tokens (should succeed)
        result = await limiter.acquire(tokens_needed=40)
        assert result['acquired'] is True
        assert result['wait_time'] == 0.0

        # Request another 20 tokens (should be rate limited)
        result = await limiter.acquire(tokens_needed=20)
        assert result['acquired'] is True
        assert result['wait_time'] > 0.0

    async def test_exponential_backoff(self):
        """Test exponential backoff on rate limits"""
        config = RateLimitConfig(
            requests_per_minute=1,
            enable_backoff=True,
            base_delay=0.1,
            max_delay=1.0
        )

        limiter = RateLimiter(config)

        # First request succeeds
        await limiter.acquire()

        # Report rate limit error
        limiter.report_rate_limit_error()

        stats = limiter.get_statistics()
        assert stats['consecutive_rate_limits'] == 1

    def test_rate_limiter_statistics(self):
        """Test statistics collection"""
        config = RateLimitConfig(requests_per_minute=10)
        limiter = RateLimiter(config)

        stats = limiter.get_statistics()
        assert 'total_requests' in stats
        assert 'rate_limited_requests' in stats
        assert 'current_capacity' in stats
        assert stats['total_requests'] == 0


class TestMetricsCollector:
    """Test metrics collector"""

    def setup_method(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.collector = MetricsCollector(self.temp_dir)

    def teardown_method(self):
        """Clean up test fixtures"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_timer_metrics(self):
        """Test timer metrics"""
        process_id = "TEST-015"

        # Start and stop timer
        self.collector.start_timer("test_operation", process_id)
        import time
        time.sleep(0.1)  # Simulate work
        duration = self.collector.stop_timer("test_operation", process_id)

        assert duration >= 0.1
        assert len(self.collector.metrics[process_id]) > 0

    def test_counter_metrics(self):
        """Test counter metrics"""
        process_id = "TEST-016"

        self.collector.increment_counter("errors", process_id, value=1.0)
        self.collector.increment_counter("errors", process_id, value=2.0)

        # Check metrics recorded
        error_metrics = [
            m for m in self.collector.metrics[process_id]
            if m.name == "errors"
        ]
        assert len(error_metrics) == 2

    def test_gauge_metrics(self):
        """Test gauge metrics"""
        process_id = "TEST-017"

        self.collector.record_gauge("context_size", process_id, 50000, "tokens")

        gauge_metrics = [
            m for m in self.collector.metrics[process_id]
            if m.name == "context_size"
        ]
        assert len(gauge_metrics) == 1
        assert gauge_metrics[0].value == 50000

    def test_phase_metrics(self):
        """Test phase metrics tracking"""
        process_id = "TEST-018"

        # Start phase
        self.collector.record_phase_start(
            process_id=process_id,
            phase_name="implementation",
            agent_name="developer"
        )

        import time
        time.sleep(0.1)

        # End phase
        self.collector.record_phase_end(
            process_id=process_id,
            phase_name="implementation",
            success=True,
            error_count=0,
            retry_count=0
        )

        # Verify phase metrics
        phase_metrics = self.collector.phase_metrics[process_id]
        assert len(phase_metrics) == 1
        assert phase_metrics[0].phase_name == "implementation"
        assert phase_metrics[0].success is True
        assert phase_metrics[0].duration_seconds >= 0.1

    def test_agent_metrics(self):
        """Test agent metrics tracking"""
        process_id = "TEST-019"

        self.collector.update_agent_metrics(
            process_id=process_id,
            agent_name="developer",
            tasks_completed=3,
            tasks_failed=1,
            execution_time=10.5,
            context_size=25000,
            api_calls=5,
            errors=1
        )

        agent_metrics = self.collector.agent_metrics[process_id]["developer"]
        assert agent_metrics.tasks_completed == 3
        assert agent_metrics.tasks_failed == 1
        assert agent_metrics.total_execution_time == 10.5
        assert agent_metrics.average_task_time == 10.5 / 4  # 4 total tasks

    def test_process_metrics_finalization(self):
        """Test process metrics finalization"""
        process_id = "TEST-020"

        # Record some phase and agent metrics
        self.collector.record_phase_start(process_id, "prd_generation")
        import time
        time.sleep(0.05)
        self.collector.record_phase_end(process_id, "prd_generation", success=True)

        self.collector.update_agent_metrics(
            process_id=process_id,
            agent_name="product_specialist",
            tasks_completed=1,
            execution_time=2.0
        )

        # Finalize
        metrics = self.collector.finalize_process_metrics(
            process_id=process_id,
            success=True,
            total_phases=5
        )

        assert metrics.process_id == process_id
        assert metrics.success is True
        assert metrics.phases_completed == 1
        assert metrics.total_phases == 5
        assert len(metrics.phase_metrics) == 1
        assert len(metrics.agent_metrics) == 1

    def test_summary_statistics(self):
        """Test summary statistics generation"""
        process_id = "TEST-021"

        # Record metrics
        self.collector.record_phase_start(process_id, "test_phase")
        import time
        time.sleep(0.05)
        self.collector.record_phase_end(process_id, "test_phase", success=True)

        # Finalize
        self.collector.finalize_process_metrics(
            process_id=process_id,
            success=True,
            total_phases=1
        )

        # Get summary
        summary = self.collector.get_summary_statistics(process_id)

        assert summary['process_id'] == process_id
        assert summary['success'] is True
        assert 'completion_rate' in summary
        assert summary['completion_rate'] == 1.0


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
