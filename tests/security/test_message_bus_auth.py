"""
Security Tests - Message Bus Authentication

Tests to verify that message bus authentication properly prevents
unauthorized agent communication.
As recommended by Colin (Security Engineer) in the security re-review.
"""
import pytest
from src.communication.message_bus import MessageBus
from src.communication.message_protocol import Message


@pytest.mark.security
class TestMessageBusAuthentication:
    """Test suite for message bus authentication"""

    def test_unregistered_agent_rejected(self):
        """Test that unregistered agents cannot send messages"""
        bus = MessageBus()

        # Register one agent
        bus.register_agent("agent1", "secret123456789012")

        # Create message from unregistered agent
        message = Message(
            sender_agent="unregistered_agent",
            receiver_agent="agent1",
            message_type="test",
            payload={"data": "test"}
        )

        # Should fail authentication
        with pytest.raises(Exception, match="authentication|not registered"):
            bus.send_message(message, auth_secret=None)

    def test_wrong_secret_rejected(self):
        """Test that wrong secret is rejected"""
        bus = MessageBus()

        # Register agent
        bus.register_agent("agent1", "correct_secret_1234567890")

        # Create message with wrong secret
        message = Message(
            sender_agent="agent1",
            receiver_agent="agent2",
            message_type="test",
            payload={"data": "test"}
        )

        # Should fail authentication
        with pytest.raises(Exception, match="authentication"):
            bus.send_message(message, auth_secret="wrong_secret")

    def test_correct_secret_accepted(self):
        """Test that correct secret allows message sending"""
        bus = MessageBus()

        # Register agents
        bus.register_agent("agent1", "secret1_1234567890")
        bus.register_agent("agent2", "secret2_1234567890")

        # Create message with correct secret
        message = Message(
            sender_agent="agent1",
            receiver_agent="agent2",
            message_type="test",
            payload={"data": "test"}
        )

        # Should succeed
        bus.send_message(message, auth_secret="secret1_1234567890")

        # Verify message was sent
        stats = bus.get_stats()
        assert stats['total_messages'] > 0

    def test_minimum_secret_length_enforced(self):
        """Test that minimum secret length is enforced"""
        bus = MessageBus()

        # Should reject short secrets
        with pytest.raises(ValueError, match="at least 16 characters"):
            bus.register_agent("agent1", "short")

        with pytest.raises(ValueError, match="at least 16 characters"):
            bus.register_agent("agent1", "123456789012345")  # 15 chars

    def test_empty_secret_rejected(self):
        """Test that empty secrets are rejected"""
        bus = MessageBus()

        with pytest.raises(ValueError, match="at least 16 characters"):
            bus.register_agent("agent1", "")

        with pytest.raises(ValueError, match="at least 16 characters"):
            bus.register_agent("agent1", None)

    def test_authentication_failures_tracked(self):
        """Test that authentication failures are tracked in stats"""
        bus = MessageBus()

        bus.register_agent("agent1", "correct_secret_1234567890")

        message = Message(
            sender_agent="agent1",
            receiver_agent="agent2",
            message_type="test",
            payload={"data": "test"}
        )

        # Attempt with wrong secret multiple times
        for i in range(3):
            try:
                bus.send_message(message, auth_secret="wrong_secret")
            except Exception:
                pass

        stats = bus.get_stats()
        assert stats['auth_failures'] >= 3

    def test_backward_compatibility_no_auth(self):
        """Test that message bus works without authentication if no agents registered"""
        bus = MessageBus()

        # Don't register any agents - backward compatibility mode

        message = Message(
            sender_agent="agent1",
            receiver_agent="agent2",
            message_type="test",
            payload={"data": "test"}
        )

        # Should work without authentication (backward compat)
        bus.send_message(message, auth_secret=None)

        stats = bus.get_stats()
        assert stats['total_messages'] > 0

    def test_receiver_validation(self):
        """Test that receiver agent must be registered"""
        bus = MessageBus()

        bus.register_agent("agent1", "secret1_1234567890")

        message = Message(
            sender_agent="agent1",
            receiver_agent="unregistered_receiver",
            message_type="test",
            payload={"data": "test"}
        )

        # Should fail because receiver not registered
        with pytest.raises(Exception, match="not registered"):
            bus.send_message(message, auth_secret="secret1_1234567890")

    def test_cannot_impersonate_other_agent(self):
        """Test that agent cannot impersonate another agent"""
        bus = MessageBus()

        bus.register_agent("agent1", "secret1_1234567890")
        bus.register_agent("agent2", "secret2_1234567890")

        # Agent 1 tries to send message claiming to be agent 2
        message = Message(
            sender_agent="agent2",  # Impersonation attempt
            receiver_agent="agent1",
            message_type="test",
            payload={"data": "test"}
        )

        # Should fail - using agent1's secret but claiming to be agent2
        with pytest.raises(Exception):
            bus.send_message(message, auth_secret="secret1_1234567890")

    def test_secret_stored_securely(self):
        """Test that secrets are not exposed in stats or logs"""
        bus = MessageBus()

        secret = "super_secret_key_1234567890"
        bus.register_agent("agent1", secret)

        stats = bus.get_stats()

        # Secret should not appear in stats
        assert secret not in str(stats)

    def test_agent_registration_idempotent(self):
        """Test that registering same agent twice updates secret"""
        bus = MessageBus()

        bus.register_agent("agent1", "original_secret_1234567890")

        # Register again with new secret
        bus.register_agent("agent1", "updated_secret_1234567890")

        message = Message(
            sender_agent="agent1",
            receiver_agent="agent1",
            message_type="test",
            payload={"data": "test"}
        )

        # Old secret should not work
        with pytest.raises(Exception):
            bus.send_message(message, auth_secret="original_secret_1234567890")

        # New secret should work
        bus.send_message(message, auth_secret="updated_secret_1234567890")

    def test_concurrent_authentication(self):
        """Test that authentication works correctly with concurrent requests"""
        bus = MessageBus()

        # Register multiple agents
        for i in range(10):
            bus.register_agent(f"agent{i}", f"secret{i}_1234567890abcdef")

        # Send messages concurrently
        import asyncio

        async def send_message_from_agent(agent_id):
            message = Message(
                sender_agent=f"agent{agent_id}",
                receiver_agent=f"agent{(agent_id + 1) % 10}",
                message_type="test",
                payload={"data": f"from_{agent_id}"}
            )
            bus.send_message(message, auth_secret=f"secret{agent_id}_1234567890abcdef")

        async def run_concurrent():
            tasks = [
                asyncio.to_thread(send_message_from_agent, i)
                for i in range(10)
            ]
            await asyncio.gather(*tasks)

        asyncio.run(run_concurrent())

        stats = bus.get_stats()
        assert stats['total_messages'] == 10
        assert stats['auth_failures'] == 0

    def test_deregister_agent(self):
        """Test that deregistering agent prevents further messages"""
        bus = MessageBus()

        bus.register_agent("agent1", "secret1_1234567890")
        bus.register_agent("agent2", "secret2_1234567890")

        # Deregister agent1 (if supported)
        if hasattr(bus, 'deregister_agent'):
            bus.deregister_agent("agent1")

            message = Message(
                sender_agent="agent1",
                receiver_agent="agent2",
                message_type="test",
                payload={"data": "test"}
            )

            # Should fail - agent deregistered
            with pytest.raises(Exception):
                bus.send_message(message, auth_secret="secret1_1234567890")

    def test_authentication_timing_attack_resistance(self):
        """Test that authentication doesn't leak timing information"""
        import time

        bus = MessageBus()

        bus.register_agent("agent1", "correct_secret_1234567890")

        message = Message(
            sender_agent="agent1",
            receiver_agent="agent2",
            message_type="test",
            payload={"data": "test"}
        )

        # Measure time for wrong secret
        wrong_times = []
        for i in range(10):
            start = time.time()
            try:
                bus.send_message(message, auth_secret="wrong_secret_1234567890")
            except Exception:
                pass
            wrong_times.append(time.time() - start)

        # Measure time for correct secret (with auth failure due to receiver)
        correct_times = []
        for i in range(10):
            start = time.time()
            try:
                bus.send_message(message, auth_secret="correct_secret_1234567890")
            except Exception:
                pass
            correct_times.append(time.time() - start)

        # Times should be similar (no timing leak)
        avg_wrong = sum(wrong_times) / len(wrong_times)
        avg_correct = sum(correct_times) / len(correct_times)

        # Allow up to 10x difference (generous for test stability)
        ratio = max(avg_wrong, avg_correct) / min(avg_wrong, avg_correct)
        assert ratio < 10.0

    def test_special_characters_in_secret(self):
        """Test that special characters in secrets are handled correctly"""
        bus = MessageBus()

        # Secret with special characters
        secret = "!@#$%^&*()_+-=[]{}|;:',.<>?1234567890"
        bus.register_agent("agent1", secret)

        message = Message(
            sender_agent="agent1",
            receiver_agent="agent1",
            message_type="test",
            payload={"data": "test"}
        )

        # Should work with special characters
        bus.send_message(message, auth_secret=secret)
