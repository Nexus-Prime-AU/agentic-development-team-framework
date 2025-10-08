#!/usr/bin/env python3
"""Quick import test"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

print("Testing critical imports...")

try:
    print("1. Testing orchestration imports...")
    from src.orchestration.sdlc_manager import SDLCManager
    from src.orchestration.state_machine import SDLCStateMachine
    print("   ✅ Orchestration OK")
except Exception as e:
    print(f"   ❌ Orchestration failed: {e}")
    sys.exit(1)

try:
    print("2. Testing agent imports...")
    from src.agents.agent_factory import AgentFactory
    from src.agents.base_agent import AgentWrapper
    from src.agents.agent_loader import AgentLoader
    print("   ✅ Agents OK")
except Exception as e:
    print(f"   ❌ Agents failed: {e}")
    sys.exit(1)

try:
    print("3. Testing communication imports...")
    from src.communication.message_bus import MessageBus
    from src.communication.message_protocol import Message
    print("   ✅ Communication OK")
except Exception as e:
    print(f"   ❌ Communication failed: {e}")
    sys.exit(1)

try:
    print("4. Testing config imports...")
    from src.config.config_loader import load_config
    config = load_config()
    print(f"   ✅ Config OK - working_dir: {config.framework.working_directory}")
except Exception as e:
    print(f"   ❌ Config failed: {e}")
    sys.exit(1)

try:
    print("5. Testing context imports...")
    from src.context.context_manager import ContextManager
    print("   ✅ Context OK")
except Exception as e:
    print(f"   ❌ Context failed: {e}")
    sys.exit(1)

print("\n✅ ALL CRITICAL IMPORTS SUCCESSFUL")
sys.exit(0)
