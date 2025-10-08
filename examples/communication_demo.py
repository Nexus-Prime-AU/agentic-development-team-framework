"""
Communication Protocol Demonstration

This script demonstrates the inter-agent communication protocols
implemented for Phase 2 of the Autonomous SDLC Framework.

It shows:
1. Message creation and validation
2. Message bus routing and delivery
3. State transfer between agents
4. Event notification broadcasting
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.communication import (
    Message,
    MessageType,
    MessageBus,
    create_task_start_message,
    create_task_complete_message,
    create_handoff_message,
    StatePackage,
    StateTransferManager,
    EventType,
    NotificationSystem,
)


async def demo_basic_messaging():
    """Demonstrate basic point-to-point messaging."""
    print("\n" + "=" * 80)
    print("DEMO 1: Basic Point-to-Point Messaging")
    print("=" * 80)

    # Create message bus
    bus = MessageBus(persistence_dir=Path("./demo_logs/messages"))

    # Create a task assignment message
    message = create_task_start_message(
        sender="engineering_manager",
        receiver="developer",
        task_id="TASK-001",
        task_description="Implement user authentication",
        correlation_id="issue-123",
        priority="high",
        estimated_hours=8
    )

    print(f"\n📤 Sending message from {message.sender_agent} to {message.receiver_agent}")
    print(f"   Message Type: {message.message_type.value}")
    print(f"   Task ID: {message.payload['task_id']}")

    # Send message
    await bus.send_message(message)

    # Receiver gets message
    received = await bus.receive_message("developer", timeout=1.0)

    if received:
        print(f"\n📥 Developer received message:")
        print(f"   Message ID: {received.message_id}")
        print(f"   Task: {received.payload['task_description']}")
        print(f"   Delivered: {received.delivered}")

    # Check stats
    stats = bus.get_statistics()
    print(f"\n📊 Message Bus Statistics:")
    print(f"   Messages Sent: {stats['messages_sent']}")
    print(f"   Messages Delivered: {stats['messages_delivered']}")


async def demo_handoff_and_state_transfer():
    """Demonstrate agent handoff with state transfer."""
    print("\n" + "=" * 80)
    print("DEMO 2: Agent Handoff with State Transfer")
    print("=" * 80)

    # Create message bus and state transfer manager
    bus = MessageBus(persistence_dir=Path("./demo_logs/messages"))
    state_mgr = StateTransferManager(storage_dir=Path("./demo_logs/state"))

    # Developer completes implementation and hands off to code reviewer
    print("\n🔄 Developer completing implementation phase...")

    # Create completion message
    completion_msg = create_task_complete_message(
        sender="developer",
        receiver="engineering_manager",
        task_id="TASK-001",
        completion_status="completed",
        artifacts=[
            "/code/auth_module.py",
            "/code/tests/test_auth.py"
        ],
        correlation_id="issue-123"
    )

    await bus.send_message(completion_msg)

    # Create state package for handoff
    state_package = state_mgr.create_state_package(
        from_phase="implementation",
        to_phase="code_review",
        from_agent="developer",
        to_agent="code_reviewer",
        transfer_id="transfer-123-impl-to-review",
        artifacts=[
            "/code/auth_module.py",
            "/code/tests/test_auth.py"
        ],
        context_summary="Implemented JWT-based authentication with refresh tokens",
        success_criteria=[
            {
                'criterion_id': 'SC-001',
                'description': 'Users can login with username and password',
                'status': 'pending'
            },
            {
                'criterion_id': 'SC-002',
                'description': 'JWT tokens expire after 1 hour',
                'status': 'pending'
            }
        ],
        metadata={'build_passed': True, 'tests_written': True}
    )

    print(f"\n📦 Creating state package:")
    print(f"   From: {state_package.from_phase} ({state_package.from_agent})")
    print(f"   To: {state_package.to_phase} ({state_package.to_agent})")
    print(f"   Artifacts: {len(state_package.artifacts)}")
    print(f"   Success Criteria: {len(state_package.success_criteria)}")

    # Transfer state
    success, error = await state_mgr.transfer_state(
        state_package,
        validate=False  # Skip validation for demo (files don't exist)
    )

    if success:
        print(f"   ✅ State transferred successfully")
    else:
        print(f"   ❌ State transfer failed: {error}")

    # Create handoff message
    handoff_msg = create_handoff_message(
        sender="engineering_manager",
        receiver="code_reviewer",
        from_phase="implementation",
        to_phase="code_review",
        state_reference=f"transfer-123-impl-to-review",
        artifacts=["/code/auth_module.py"],
        correlation_id="issue-123"
    )

    await bus.send_message(handoff_msg)

    # Code reviewer receives handoff
    received_handoff = await bus.receive_message("code_reviewer", timeout=1.0)

    if received_handoff:
        print(f"\n📥 Code Reviewer received handoff:")
        print(f"   From Phase: {received_handoff.payload['from_phase']}")
        print(f"   To Phase: {received_handoff.payload['to_phase']}")
        print(f"   State Reference: {received_handoff.payload['state_reference']}")

        # Load state
        loaded_state = await state_mgr.load_state(
            received_handoff.payload['state_reference']
        )

        if loaded_state:
            print(f"\n📋 Loaded State Package:")
            print(f"   Context: {loaded_state.context_summary}")
            print(f"   Metadata: {loaded_state.metadata}")


async def demo_event_broadcasting():
    """Demonstrate event broadcasting and subscriptions."""
    print("\n" + "=" * 80)
    print("DEMO 3: Event Broadcasting and Subscriptions")
    print("=" * 80)

    # Create message bus and notification system
    bus = MessageBus(persistence_dir=Path("./demo_logs/messages"))
    notifier = NotificationSystem(bus)

    # Subscribe agents to events
    print("\n📢 Setting up event subscriptions:")

    # Engineering manager subscribes to all phase events
    notifier.subscribe_to_event("engineering_manager", EventType.PHASE_STARTED)
    notifier.subscribe_to_event("engineering_manager", EventType.PHASE_COMPLETED)
    notifier.subscribe_to_event("engineering_manager", EventType.PHASE_FAILED)
    print("   ✓ engineering_manager subscribed to phase events")

    # QA tester subscribes to test and screenshot events
    notifier.subscribe_to_event("qa_tester", EventType.TESTS_COMPLETED)
    notifier.subscribe_to_event("qa_tester", EventType.SCREENSHOT_CAPTURED)
    print("   ✓ qa_tester subscribed to test events")

    # All agents subscribe to process completion
    for agent in ["engineering_manager", "developer", "code_reviewer", "qa_tester"]:
        notifier.subscribe_to_event(agent, EventType.PROCESS_COMPLETED)
    print("   ✓ All agents subscribed to process completion")

    # Broadcast phase started event
    print("\n📣 Broadcasting: Phase Started")
    count = await notifier.notify_phase_started(
        agent_name="engineering_manager",
        phase_name="code_review",
        process_id="issue-123",
        details="Code review phase initiated"
    )
    print(f"   📬 {count} agents notified")

    # Broadcast screenshot captured event
    print("\n📣 Broadcasting: Screenshot Captured")
    count = await notifier.notify_screenshot_captured(
        agent_name="qa_tester",
        screenshot_path="/screenshots/issue-123/login-success.png",
        success_criterion_id="SC-001",
        process_id="issue-123",
        test_case="test_user_login"
    )
    print(f"   📬 {count} agents notified")

    # Broadcast process completed event
    print("\n📣 Broadcasting: Process Completed")
    count = await notifier.notify_process_completed(
        agent_name="engineering_manager",
        process_id="issue-123",
        duration_minutes=45,
        phases_completed=6
    )
    print(f"   📬 {count} agents notified")

    # Show statistics
    stats = notifier.get_statistics()
    print(f"\n📊 Notification System Statistics:")
    print(f"   Events Broadcast: {stats['events_broadcast']}")
    print(f"   Notifications Sent: {stats['notifications_sent']}")
    print(f"   Total Subscribers: {stats['total_subscribers']}")

    # Show event history
    history = notifier.get_event_history(limit=10)
    print(f"\n📜 Recent Events ({len(history)}):")
    for event in history:
        print(f"   • {event.event_type.value} from {event.source_agent}")


async def demo_message_filtering():
    """Demonstrate message filtering and querying."""
    print("\n" + "=" * 80)
    print("DEMO 4: Message Filtering and History")
    print("=" * 80)

    bus = MessageBus(persistence_dir=Path("./demo_logs/messages"))

    # Send several messages
    messages = [
        create_task_start_message(
            "engineering_manager", "developer",
            "TASK-001", "Build feature A", "issue-100"
        ),
        create_task_start_message(
            "engineering_manager", "developer",
            "TASK-002", "Build feature B", "issue-100"
        ),
        create_task_complete_message(
            "developer", "engineering_manager",
            "TASK-001", "completed", correlation_id="issue-100"
        ),
        create_task_start_message(
            "engineering_manager", "tester",
            "TASK-003", "Test feature A", "issue-100"
        ),
    ]

    print(f"\n📤 Sending {len(messages)} messages...")
    for msg in messages:
        await bus.send_message(msg)

    # Query message history
    print(f"\n🔍 Querying message history:")

    # Get all messages for developer
    developer_msgs = bus.get_message_history(agent_name="developer")
    print(f"   Messages involving developer: {len(developer_msgs)}")

    # Get all TASK_START messages
    task_start_msgs = bus.get_message_history(message_type=MessageType.TASK_START)
    print(f"   TASK_START messages: {len(task_start_msgs)}")

    # Get all messages for issue-100
    issue_msgs = bus.get_message_history(correlation_id="issue-100")
    print(f"   Messages for issue-100: {len(issue_msgs)}")

    # Check queue sizes
    print(f"\n📬 Current queue sizes:")
    print(f"   developer: {bus.get_queue_size('developer')}")
    print(f"   engineering_manager: {bus.get_queue_size('engineering_manager')}")
    print(f"   tester: {bus.get_queue_size('tester')}")


async def main():
    """Run all demonstration scenarios."""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 14 + "AUTONOMOUS SDLC FRAMEWORK - PHASE 2" + " " * 29 + "║")
    print("║" + " " * 18 + "Communication Protocol Demo" + " " * 33 + "║")
    print("╚" + "=" * 78 + "╝")

    # Create demo directories
    Path("./demo_logs/messages").mkdir(parents=True, exist_ok=True)
    Path("./demo_logs/state").mkdir(parents=True, exist_ok=True)

    # Run demonstrations
    await demo_basic_messaging()
    await demo_handoff_and_state_transfer()
    await demo_event_broadcasting()
    await demo_message_filtering()

    print("\n" + "=" * 80)
    print("✅ All demonstrations completed successfully!")
    print("=" * 80)
    print("\nKey Features Demonstrated:")
    print("  ✓ Point-to-point messaging with validation")
    print("  ✓ Async message delivery and queuing")
    print("  ✓ State transfer between agents")
    print("  ✓ Event broadcasting and subscriptions")
    print("  ✓ Message persistence for audit trail")
    print("  ✓ Message filtering and history queries")
    print("  ✓ Correlation ID tracking across messages")
    print("\n")


if __name__ == "__main__":
    asyncio.run(main())
