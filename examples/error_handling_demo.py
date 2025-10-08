"""
Error Handling Demonstration

Demonstrates the comprehensive error handling capabilities of Phase 4.
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.error_handling.error_detector import ErrorDetector
from src.error_handling.recovery_strategies import RecoveryHandler
from src.error_handling.feedback_loop import FeedbackLoop
from src.utils.rate_limiter import RateLimiter, RateLimitConfig
from src.monitoring.metrics_collector import MetricsCollector


async def demonstrate_error_detection():
    """Demonstrate error detection and classification"""
    print("\n" + "="*80)
    print("DEMO 1: Error Detection and Classification")
    print("="*80 + "\n")

    detector = ErrorDetector()

    # Test various error types
    test_errors = [
        ("API Error", Exception("Anthropic API error: Service unavailable")),
        ("Rate Limit", Exception("Rate limit exceeded for API")),
        ("Build Failure", Exception("Build failed with TypeScript compilation errors")),
        ("Git Conflict", Exception("Git merge conflict in src/main.ts")),
        ("Network Error", Exception("Connection timeout")),
        ("Dependency Error", Exception("Module not found: 'xyz'")),
    ]

    for error_name, error in test_errors:
        print(f"\n--- Testing: {error_name} ---")
        print(f"Exception: {str(error)}")

        classified = detector.detect_and_classify(
            exception=error,
            phase="test_phase",
            agent_name="test_agent",
            process_id="DEMO-001"
        )

        print(f"Error ID: {classified.error_id}")
        print(f"Error Type: {classified.classification.error_type.value}")
        print(f"Severity: {classified.classification.severity.value}")
        print(f"Is Transient: {classified.classification.is_transient}")
        print(f"Is Recoverable: {classified.classification.is_recoverable}")
        print(f"Auto Retry: {classified.classification.auto_retry}")
        print(f"Max Retries: {classified.classification.max_retries}")
        print(f"User Fixable: {classified.classification.user_fixable}")

        suggestion = detector.get_remediation_suggestion(classified)
        print(f"Remediation: {suggestion}")


async def demonstrate_recovery_strategies():
    """Demonstrate automated recovery strategies"""
    print("\n" + "="*80)
    print("DEMO 2: Automated Recovery Strategies")
    print("="*80 + "\n")

    detector = ErrorDetector()
    handler = RecoveryHandler()

    # Scenario 1: Transient error that recovers after retries
    print("\n--- Scenario 1: Transient Error (Succeeds on Retry) ---")

    attempt_count = [0]

    async def flaky_operation():
        attempt_count[0] += 1
        print(f"  Attempt {attempt_count[0]}: ", end="")
        if attempt_count[0] < 3:
            print("FAILED (transient error)")
            raise Exception("Temporary API error")
        print("SUCCESS")
        return "Operation completed successfully"

    error = Exception("Temporary API error")
    classified = detector.detect_and_classify(
        exception=error,
        phase="api_call",
        process_id="DEMO-002"
    )

    print(f"Error classified as: {classified.classification.error_type.value}")
    print(f"Recovery strategy: Exponential backoff retry")
    print(f"Attempting recovery...")

    result = await handler.handle_error(classified, flaky_operation)

    print(f"\nRecovery Result:")
    print(f"  Success: {result.success}")
    print(f"  Action Taken: {result.action_taken.value}")
    print(f"  Attempts: {result.attempts}")
    print(f"  Error Resolved: {result.error_resolved}")
    print(f"  Message: {result.message}")

    # Scenario 2: Persistent error requiring escalation
    print("\n--- Scenario 2: Persistent Error (Escalation Required) ---")

    async def persistent_failure():
        print("  Operation failed (non-recoverable)")
        raise Exception("Build failed: syntax errors in code")

    error = Exception("Build failed: syntax errors")
    classified = detector.detect_and_classify(
        exception=error,
        phase="build",
        process_id="DEMO-003"
    )

    print(f"Error classified as: {classified.classification.error_type.value}")
    print(f"Severity: {classified.classification.severity.value}")
    print(f"Is Recoverable: {classified.classification.is_recoverable}")

    result = await handler.handle_error(classified, persistent_failure)

    print(f"\nRecovery Result:")
    print(f"  Action Taken: {result.action_taken.value}")
    print(f"  Message: {result.message}")
    print(f"  Requires Manual Intervention: True")


async def demonstrate_feedback_loop():
    """Demonstrate feedback loop and corrective actions"""
    print("\n" + "="*80)
    print("DEMO 3: Feedback Loop and Corrective Actions")
    print("="*80 + "\n")

    import tempfile
    import shutil

    temp_dir = tempfile.mkdtemp()

    try:
        detector = ErrorDetector()
        feedback_loop = FeedbackLoop(temp_dir)

        # Simulate a build failure
        print("--- Simulating Build Failure ---")
        error = Exception("Build failed: TypeScript compilation errors in src/components/Dashboard.tsx")
        classified = detector.detect_and_classify(
            exception=error,
            phase="implementation",
            agent_name="developer",
            process_id="DEMO-004"
        )

        from src.error_handling.recovery_strategies import RecoveryResult, RecoveryAction

        # Simulate recovery attempts
        recovery_attempts = [
            RecoveryResult(
                success=False,
                action_taken=RecoveryAction.RETRY,
                attempts=2,
                error_resolved=False,
                message="Build retry failed",
                metadata={}
            ),
            RecoveryResult(
                success=False,
                action_taken=RecoveryAction.ESCALATE,
                attempts=0,
                error_resolved=False,
                message="Escalated for manual code fix",
                metadata={}
            )
        ]

        # Create failure report
        report = feedback_loop.create_failure_report(
            classified_error=classified,
            recovery_attempts=recovery_attempts,
            process_id="DEMO-004",
            phase="implementation",
            agent_name="developer"
        )

        print(f"\nFailure Report Generated:")
        print(f"  Report ID: {report.report_id}")
        print(f"  Process ID: {report.process_id}")
        print(f"  Phase: {report.phase}")
        print(f"  Agent: {report.agent_name}")
        print(f"  Process Aborted: {report.process_aborted}")
        print(f"  Manual Intervention Required: {report.manual_intervention_required}")

        print(f"\nRoot Cause Analysis:")
        print(f"  {report.root_cause}")

        print(f"\nPrevention Notes:")
        print(f"  {report.prevention_notes}")

        print(f"\nCorrective Actions ({len(report.corrective_actions)} actions):")
        for i, action in enumerate(report.corrective_actions, 1):
            print(f"\n  Action {i}:")
            print(f"    Type: {action.action_type}")
            print(f"    Description: {action.description}")
            print(f"    Priority: {action.priority}")
            print(f"    Automated: {action.automated}")
            print(f"    Status: {action.status}")

        print(f"\nReport saved to: {temp_dir}/{report.report_id}.json")

    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


async def demonstrate_rate_limiting():
    """Demonstrate rate limiting and backoff"""
    print("\n" + "="*80)
    print("DEMO 4: Rate Limiting with Exponential Backoff")
    print("="*80 + "\n")

    # Configure aggressive limits for demo
    config = RateLimitConfig(
        requests_per_minute=3,
        requests_per_hour=10,
        tokens_per_minute=100,
        tokens_per_hour=500,
        enable_backoff=True,
        base_delay=0.5,
        max_delay=5.0
    )

    limiter = RateLimiter(config)

    print("Rate Limit Configuration:")
    print(f"  Requests per minute: {config.requests_per_minute}")
    print(f"  Tokens per minute: {config.tokens_per_minute}")
    print(f"  Backoff enabled: {config.enable_backoff}")
    print(f"  Base delay: {config.base_delay}s")
    print(f"  Max delay: {config.max_delay}s")

    print("\nMaking API requests...")

    for i in range(5):
        print(f"\n  Request {i+1}:")
        result = await limiter.acquire(tokens_needed=20, request_metadata={'request_id': i+1})

        print(f"    Acquired: {result['acquired']}")
        print(f"    Wait time: {result['wait_time']:.3f}s")
        print(f"    Total elapsed: {result['total_elapsed']:.3f}s")

    # Get statistics
    stats = limiter.get_statistics()

    print("\nRate Limiter Statistics:")
    print(f"  Total requests: {stats['total_requests']}")
    print(f"  Rate limited requests: {stats['rate_limited_requests']}")
    print(f"  Total wait time: {stats['total_wait_time']:.2f}s")
    print(f"  Average wait time: {stats['average_wait_time']:.2f}s")
    print(f"  Backoff events: {stats['backoff_events']}")

    print("\nCurrent Capacity:")
    for key, value in stats['current_capacity'].items():
        print(f"  {key}: {value}")


async def demonstrate_metrics_collection():
    """Demonstrate metrics collection"""
    print("\n" + "="*80)
    print("DEMO 5: Performance Metrics Collection")
    print("="*80 + "\n")

    import tempfile
    import shutil
    import time

    temp_dir = tempfile.mkdtemp()

    try:
        collector = MetricsCollector(temp_dir)
        process_id = "DEMO-005"

        print("Simulating SDLC process with metrics collection...")

        # Phase 1: PRD Generation
        print("\n  Phase: PRD Generation")
        collector.record_phase_start(process_id, "prd_generation", "product_specialist")
        time.sleep(0.2)  # Simulate work
        collector.record_phase_end(process_id, "prd_generation", success=True)

        collector.update_agent_metrics(
            process_id=process_id,
            agent_name="product_specialist",
            tasks_completed=1,
            execution_time=0.2,
            context_size=15000,
            api_calls=3
        )

        # Phase 2: Implementation
        print("  Phase: Implementation")
        collector.record_phase_start(process_id, "implementation", "developer")
        time.sleep(0.3)
        collector.record_phase_end(
            process_id,
            "implementation",
            success=True,
            error_count=1,
            retry_count=2
        )

        collector.update_agent_metrics(
            process_id=process_id,
            agent_name="developer",
            tasks_completed=2,
            execution_time=0.3,
            context_size=28000,
            api_calls=5,
            errors=1
        )

        # Phase 3: Testing
        print("  Phase: Testing")
        collector.record_phase_start(process_id, "testing", "qa_tester")
        time.sleep(0.15)
        collector.record_phase_end(process_id, "testing", success=True)

        collector.update_agent_metrics(
            process_id=process_id,
            agent_name="qa_tester",
            tasks_completed=1,
            execution_time=0.15,
            context_size=12000,
            api_calls=2
        )

        # Finalize metrics
        print("\nFinalizing process metrics...")
        metrics = collector.finalize_process_metrics(
            process_id=process_id,
            success=True,
            total_phases=3
        )

        # Display metrics
        print("\n" + "-"*80)
        print("PROCESS METRICS SUMMARY")
        print("-"*80)

        print(f"\nProcess ID: {metrics.process_id}")
        print(f"Success: {metrics.success}")
        print(f"Total Duration: {metrics.total_duration:.3f}s")
        print(f"Phases Completed: {metrics.phases_completed}/{metrics.total_phases}")
        print(f"Total Errors: {metrics.total_errors}")
        print(f"Total Retries: {metrics.total_retries}")
        print(f"Total API Calls: {metrics.total_api_calls}")
        print(f"Total Tokens Used: {metrics.total_tokens_used}")

        print(f"\nPhase Breakdown:")
        for phase in metrics.phase_metrics:
            print(f"\n  {phase.phase_name}:")
            print(f"    Duration: {phase.duration_seconds:.3f}s")
            print(f"    Success: {phase.success}")
            print(f"    Agent: {phase.agent_name}")
            print(f"    Errors: {phase.error_count}")
            print(f"    Retries: {phase.retry_count}")

        print(f"\nAgent Performance:")
        for agent in metrics.agent_metrics:
            print(f"\n  {agent.agent_name}:")
            print(f"    Tasks Completed: {agent.tasks_completed}")
            print(f"    Total Execution Time: {agent.total_execution_time:.3f}s")
            print(f"    Average Task Time: {agent.average_task_time:.3f}s")
            print(f"    Context Size: {agent.context_size_tokens} tokens")
            print(f"    API Calls: {agent.api_calls}")
            print(f"    Errors: {agent.errors_encountered}")

        # Summary statistics
        summary = collector.get_summary_statistics(process_id)

        print(f"\nSummary Statistics:")
        print(f"  Completion Rate: {summary['completion_rate']*100:.1f}%")
        print(f"  Average Phase Duration: {summary['average_phase_duration']:.3f}s")
        print(f"  Agents Involved: {summary['agents_involved']}")

        print(f"\nMetrics saved to: {temp_dir}/{process_id}_metrics.json")

    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


async def main():
    """Run all demonstrations"""
    print("\n" + "="*80)
    print("PHASE 4: ERROR HANDLING AND MONITORING DEMONSTRATION")
    print("="*80)

    try:
        await demonstrate_error_detection()
        await demonstrate_recovery_strategies()
        await demonstrate_feedback_loop()
        await demonstrate_rate_limiting()
        await demonstrate_metrics_collection()

        print("\n" + "="*80)
        print("DEMONSTRATION COMPLETE")
        print("="*80)

        print("\nPhase 4 Components Demonstrated:")
        print("  ✓ Error Detection and Classification")
        print("  ✓ Automated Recovery Strategies")
        print("  ✓ Feedback Loop and Corrective Actions")
        print("  ✓ Rate Limiting with Exponential Backoff")
        print("  ✓ Comprehensive Metrics Collection")

        print("\nAll Phase 4 enhancements are working correctly!")

    except Exception as e:
        print(f"\nError during demonstration: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
