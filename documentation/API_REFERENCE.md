# Autonomous SDLC Framework - API Reference

**Version:** 1.0.0
**Last Updated:** 2025-10-05

## Table of Contents

1. [Overview](#overview)
2. [Main Framework API](#main-framework-api)
3. [Configuration API](#configuration-api)
4. [Requirements Processing API](#requirements-processing-api)
5. [Agent API](#agent-api)
6. [Communication API](#communication-api)
7. [Git Integration API](#git-integration-api)
8. [State Management API](#state-management-api)
9. [Logging API](#logging-api)
10. [Notification API](#notification-api)
11. [Code Examples](#code-examples)

---

## Overview

This document provides complete API reference for programmatic usage of the Autonomous SDLC Framework. All APIs use Python 3.10+ with async/await patterns.

### Installation

```python
# Add framework to Python path
import sys
from pathlib import Path
sys.path.insert(0, str(Path("/Users/shanespeering/Dev/dev team 1a")))
```

### Basic Usage

```python
import asyncio
from run_sdlc import SDLCFramework

async def main():
    framework = SDLCFramework()
    success = await framework.run_from_issue_number("001")
    print(f"Process {'succeeded' if success else 'failed'}")

asyncio.run(main())
```

---

## Main Framework API

### SDLCFramework Class

**Location**: `run_sdlc.py`

Primary interface for framework operations.

#### Constructor

```python
SDLCFramework(config_path: Optional[str] = None)
```

**Parameters**:
- `config_path` (str, optional): Path to configuration file. Defaults to `config/config.yaml`

**Returns**: `SDLCFramework` instance

**Example**:
```python
# Default configuration
framework = SDLCFramework()

# Custom configuration
framework = SDLCFramework(config_path="/path/to/config.yaml")
```

#### Methods

##### run_from_requirements_file

```python
async def run_from_requirements_file(
    self,
    requirements_path: str
) -> bool
```

Run SDLC process from a requirements file.

**Parameters**:
- `requirements_path` (str): Path to requirements file

**Returns**: `bool` - True if process completed successfully

**Example**:
```python
success = await framework.run_from_requirements_file(
    "requirements/123.txt"
)
```

##### run_from_issue_number

```python
async def run_from_issue_number(
    self,
    issue_number: str
) -> bool
```

Run SDLC process from an issue number.

**Parameters**:
- `issue_number` (str): GitHub issue number

**Returns**: `bool` - True if process completed successfully

**Example**:
```python
success = await framework.run_from_issue_number("123")
```

##### recover_process

```python
async def recover_process(
    self,
    process_id: str
) -> bool
```

Recover and resume an interrupted process.

**Parameters**:
- `process_id` (str): Process ID to recover

**Returns**: `bool` - True if recovery successful

**Example**:
```python
success = await framework.recover_process("123")
```

##### list_processes

```python
async def list_processes(self) -> None
```

List all processes with saved state. Prints to stdout.

**Example**:
```python
await framework.list_processes()
```

---

## Configuration API

### ConfigLoader Class

**Location**: `src/config/config_loader.py`

Loads and validates configuration from YAML files.

#### load_config

```python
@staticmethod
def load_config(config_path: str) -> Config
```

Load configuration from file.

**Parameters**:
- `config_path` (str): Path to config.yaml

**Returns**: `Config` object

**Raises**:
- `FileNotFoundError`: If config file doesn't exist
- `ValueError`: If configuration is invalid

**Example**:
```python
from src.config.config_loader import ConfigLoader

config = ConfigLoader.load_config("config/config.yaml")
print(f"Working directory: {config.framework.working_directory}")
```

#### load_agent_mapping

```python
@staticmethod
def load_agent_mapping(mapping_path: str) -> Dict[str, AgentRole]
```

Load agent-to-role mappings.

**Parameters**:
- `mapping_path` (str): Path to agents_mapping.yaml

**Returns**: Dict mapping role names to agent configurations

**Example**:
```python
mapping = ConfigLoader.load_agent_mapping("config/agents_mapping.yaml")
print(f"Product Specialist: {mapping['product_specialist'].agent_name}")
```

### Config Data Classes

```python
@dataclass
class FrameworkConfig:
    working_directory: str
    max_concurrent_processes: int
    process_timeout_hours: int

@dataclass
class GitConfig:
    default_branch: str
    feature_branch_prefix: str
    commit_message_template: str
    auto_push: bool
    handle_simple_conflicts: bool

@dataclass
class AgentConfig:
    definitions_path: str
    context_token_limit: int
    context_summarization_threshold: float

@dataclass
class Config:
    framework: FrameworkConfig
    git: GitConfig
    agent: AgentConfig
    logging: LoggingConfig
    notifications: NotificationConfig
    rate_limiting: RateLimitConfig
    sdlc_phases: List[PhaseConfig]
    build: BuildConfig
    pull_request: PullRequestConfig
```

**Usage**:
```python
config = ConfigLoader.load_config("config/config.yaml")

# Access nested configuration
working_dir = config.framework.working_directory
default_branch = config.git.default_branch
context_limit = config.agent.context_token_limit
```

---

## Requirements Processing API

### RequirementsProcessor Class

**Location**: `src/requirements/processor.py`

Parse and validate requirements files.

#### parse_file

```python
def parse_file(self, file_path: str) -> RequirementsDocument
```

Parse a requirements file.

**Parameters**:
- `file_path` (str): Path to requirements file

**Returns**: `RequirementsDocument` object

**Example**:
```python
from src.requirements.processor import RequirementsProcessor

processor = RequirementsProcessor()
doc = processor.parse_file("requirements/123.txt")

print(f"Issue: {doc.issue_number}")
print(f"Title: {doc.title}")
print(f"Success Criteria: {len(doc.success_criteria)}")
```

#### validate_requirements

```python
def validate_requirements(
    self,
    doc: RequirementsDocument
) -> Tuple[bool, List[str]]
```

Validate requirements document.

**Parameters**:
- `doc` (RequirementsDocument): Document to validate

**Returns**: Tuple of (is_valid, list_of_warnings)

**Example**:
```python
is_valid, warnings = processor.validate_requirements(doc)

if warnings:
    for warning in warnings:
        print(f"Warning: {warning}")
```

#### extract_success_criteria

```python
def extract_success_criteria(
    self,
    content: str
) -> List[SuccessCriterion]
```

Extract success criteria from content.

**Parameters**:
- `content` (str): Requirements document content

**Returns**: List of `SuccessCriterion` objects

**Example**:
```python
criteria = processor.extract_success_criteria(content)

for criterion in criteria:
    print(f"- {criterion.description}")
```

### RequirementsDocument Class

```python
@dataclass
class RequirementsDocument:
    issue_number: str
    title: str
    description: str
    requirements: List[str]
    success_criteria: List[SuccessCriterion]
    additional_instructions: str
    raw_content: str
```

### SuccessCriterion Class

```python
@dataclass
class SuccessCriterion:
    id: str
    description: str
    validation_method: str = "screenshot"
    priority: str = "required"
```

---

## Agent API

### BaseAgent Class

**Location**: `src/agents/base_agent.py`

Base class for all agents.

#### Constructor

```python
def __init__(
    self,
    name: str,
    role: str,
    config: Config,
    message_bus: MessageBus,
    context_manager: ContextManager
)
```

#### Abstract Methods

```python
@abstractmethod
async def handle_task(self, task: Task) -> TaskResult:
    """Handle assigned task - must be implemented by subclass"""
    pass
```

#### execute_with_context

```python
async def execute_with_context(
    self,
    task: Task
) -> TaskResult
```

Execute task with context loading/saving.

**Parameters**:
- `task` (Task): Task to execute

**Returns**: `TaskResult`

### Task Class

```python
@dataclass
class Task:
    task_id: str
    process_id: str
    description: str
    task_type: str
    payload: Dict
    acceptance_criteria: List[str]
    dependencies: List[str]
```

### TaskResult Class

```python
@dataclass
class TaskResult:
    success: bool
    task_id: str
    artifacts: Dict[str, str]  # {artifact_type: path}
    metadata: Dict
    errors: List[str]
    warnings: List[str]
```

### AgentFactory Class

**Location**: `src/agents/agent_factory.py`

Create and manage agent instances.

```python
class AgentFactory:
    def create_agent(self, role: str) -> BaseAgent
    def get_agent(self, role: str) -> BaseAgent
    def list_available_roles(self) -> List[str]
```

**Example**:
```python
from src.agents.agent_factory import AgentFactory

factory = AgentFactory(config, message_bus, context_manager)

# Create agent
developer = factory.create_agent("developer")

# Get or create agent (cached)
reviewer = factory.get_agent("code_reviewer")

# List roles
roles = factory.list_available_roles()
print(f"Available roles: {roles}")
```

---

## Communication API

### MessageBus Class

**Location**: `src/communication/message_bus.py`

Inter-agent message routing.

#### publish

```python
def publish(self, message: Message) -> str
```

Publish a message to the bus.

**Parameters**:
- `message` (Message): Message to publish

**Returns**: `str` - Message ID (UUID)

**Example**:
```python
from src.communication.message_bus import MessageBus, Message, MessageType

message_bus = MessageBus()

message = Message(
    sender_agent="Lead Developer",
    receiver_agent="Developer",
    message_type=MessageType.TASK_ASSIGNMENT,
    payload={"task_id": "TASK-001", "description": "Implement login"},
    correlation_id="123"
)

message_id = message_bus.publish(message)
```

#### subscribe

```python
def subscribe(
    self,
    agent_name: str,
    handler: Callable[[Message], None]
) -> None
```

Subscribe to messages for an agent.

**Parameters**:
- `agent_name` (str): Agent name to receive messages for
- `handler` (Callable): Function to handle messages

**Example**:
```python
def handle_message(message: Message):
    print(f"Received: {message.message_type}")

message_bus.subscribe("Developer", handle_message)
```

#### get_messages

```python
def get_messages(
    self,
    agent_name: str,
    unread_only: bool = True
) -> List[Message]
```

Get messages for an agent.

**Parameters**:
- `agent_name` (str): Agent name
- `unread_only` (bool): Only return unread messages

**Returns**: List of `Message` objects

#### acknowledge

```python
def acknowledge(self, message_id: str) -> None
```

Mark message as read.

**Parameters**:
- `message_id` (str): Message ID to acknowledge

### Message Class

```python
@dataclass
class Message:
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    sender_agent: str = ""
    receiver_agent: str = ""
    message_type: MessageType = MessageType.NOTIFICATION
    payload: Dict = field(default_factory=dict)
    correlation_id: str = ""
    reply_to: Optional[str] = None
```

### MessageType Enum

```python
class MessageType(Enum):
    TASK_ASSIGNMENT = "task_assignment"
    TASK_COMPLETE = "task_complete"
    TASK_FAILED = "task_failed"
    VALIDATION_REQUEST = "validation_request"
    VALIDATION_RESULT = "validation_result"
    PHASE_TRANSITION = "phase_transition"
    ERROR_REPORT = "error_report"
    NOTIFICATION = "notification"
```

### StateTransferManager Class

**Location**: `src/communication/state_transfer.py`

Manage state transfers between phases.

```python
class StateTransferManager:
    def create_transfer(
        self,
        from_phase: SDLCPhase,
        to_phase: SDLCPhase,
        artifacts: Dict[str, str],
        context_summary: str
    ) -> StateTransfer

    def save_transfer(self, transfer: StateTransfer) -> None
    def load_transfer(self, transfer_id: str) -> StateTransfer
```

---

## Git Integration API

### GitManager Class

**Location**: `src/git/git_manager.py`

Git operations for code implementation.

#### Constructor

```python
def __init__(
    self,
    repo_path: str,
    config: GitConfig
)
```

**Parameters**:
- `repo_path` (str): Path to Git repository
- `config` (GitConfig): Git configuration

#### create_branch

```python
def create_branch(
    self,
    issue_number: str,
    description: str
) -> str
```

Create a feature branch.

**Parameters**:
- `issue_number` (str): Issue number
- `description` (str): Branch description

**Returns**: `str` - Branch name created

**Example**:
```python
from src.git.git_manager import GitManager

git = GitManager("/path/to/repo", config.git)

branch = git.create_branch("123", "add-login-feature")
# Returns: "feature/123-add-login-feature"
```

#### commit_changes

```python
def commit_changes(
    self,
    message: str,
    files: Optional[List[str]] = None
) -> str
```

Commit changes to the repository.

**Parameters**:
- `message` (str): Commit message
- `files` (List[str], optional): Specific files to commit. If None, commits all changes.

**Returns**: `str` - Commit hash

**Example**:
```python
commit_hash = git.commit_changes(
    "[123] Implement login form",
    files=["src/components/LoginForm.tsx"]
)
```

#### push_branch

```python
def push_branch(
    self,
    branch_name: str,
    set_upstream: bool = True
) -> bool
```

Push branch to remote.

**Parameters**:
- `branch_name` (str): Branch to push
- `set_upstream` (bool): Set upstream tracking

**Returns**: `bool` - True if push successful

#### detect_conflicts

```python
def detect_conflicts(self) -> List[MergeConflict]
```

Detect merge conflicts.

**Returns**: List of `MergeConflict` objects

#### resolve_simple_conflicts

```python
def resolve_simple_conflicts(self) -> bool
```

Automatically resolve simple conflicts.

**Returns**: `bool` - True if all conflicts resolved

#### get_diff

```python
def get_diff(
    self,
    branch1: str = "HEAD",
    branch2: str = "main"
) -> str
```

Get diff between branches.

**Parameters**:
- `branch1` (str): First branch
- `branch2` (str): Second branch

**Returns**: `str` - Diff output

### MergeConflict Class

```python
@dataclass
class MergeConflict:
    file_path: str
    conflict_type: ConflictType
    complexity: ConflictComplexity
    content: str
```

---

## State Management API

### SDLCManager Class

**Location**: `src/orchestration/sdlc_manager.py`

Main orchestration manager.

#### start_process

```python
async def start_process(
    self,
    process_id: str,
    requirements_path: str,
    success_criteria: List[SuccessCriterion]
) -> ProcessState
```

Start a new SDLC process.

**Parameters**:
- `process_id` (str): Process identifier (usually issue number)
- `requirements_path` (str): Path to requirements file
- `success_criteria` (List[SuccessCriterion]): Success criteria to validate

**Returns**: `ProcessState`

#### get_process_state

```python
def get_process_state(self, process_id: str) -> Optional[ProcessState]
```

Get current state of a process.

**Parameters**:
- `process_id` (str): Process ID

**Returns**: `ProcessState` or None if not found

### StateMachine Class

**Location**: `src/orchestration/state_machine.py`

SDLC state machine.

```python
class StateMachine:
    def can_transition(
        self,
        from_phase: SDLCPhase,
        to_phase: SDLCPhase
    ) -> bool

    def validate_transition(
        self,
        from_phase: SDLCPhase,
        to_phase: SDLCPhase,
        process_state: ProcessState
    ) -> Tuple[bool, List[str]]

    def is_terminal_state(self, phase: SDLCPhase) -> bool
```

### ProcessState Class

**Location**: `src/orchestration/process_state.py`

```python
@dataclass
class ProcessState:
    process_id: str
    current_phase: SDLCPhase
    phase_history: List[SDLCPhase]
    artifacts: Dict[str, str]
    checkpoints: List[Dict]
    metadata: Dict
    created_at: str
    updated_at: str
    errors: List[str]

    def create_checkpoint(self) -> Dict
    def restore_from_checkpoint(self, checkpoint: Dict) -> None
    def add_artifact(self, artifact_type: str, path: str) -> None
    def get_artifact(self, artifact_type: str) -> Optional[str]
```

### ProcessStatePersistence Class

**Location**: `src/orchestration/process_state.py`

```python
class ProcessStatePersistence:
    async def save_state(self, state: ProcessState) -> None
    async def load_state(self, process_id: str) -> Optional[ProcessState]
    async def recover_process(
        self,
        process_id: str,
        validate_previous_phases: bool = True
    ) -> Optional[ProcessState]
    def list_processes(self) -> List[str]
    def get_state_summary(self, process_id: str) -> Optional[Dict]
```

---

## Logging API

### StructuredLogger Class

**Location**: `src/utils/logger.py`

Structured JSON logging.

#### Constructor

```python
def __init__(
    self,
    name: str,
    process_id: Optional[str] = None
)
```

#### Methods

```python
def info(self, message: str, extra: Dict = {}) -> None
def debug(self, message: str, extra: Dict = {}) -> None
def warning(self, message: str, extra: Dict = {}) -> None
def error(self, message: str, extra: Dict = {}) -> None
def critical(self, message: str, extra: Dict = {}) -> None
def audit(self, action: str, details: Dict = {}) -> None
```

**Example**:
```python
from src.utils.logger import StructuredLogger

logger = StructuredLogger("MyComponent", process_id="123")

logger.info("Process started", extra={"phase": "prd_generation"})
logger.warning("API rate limit approaching", extra={"usage": "45/50"})
logger.error("Build failed", extra={"exit_code": 1})
logger.audit("code_committed", details={"commit": "abc123", "files": 5})
```

---

## Notification API

### NotificationSystem Class

**Location**: `src/communication/notification_system.py`

User notifications.

```python
class NotificationSystem:
    def notify_process_started(
        self,
        process_id: str,
        issue_title: str
    ) -> None

    def notify_phase_transition(
        self,
        process_id: str,
        from_phase: SDLCPhase,
        to_phase: SDLCPhase
    ) -> None

    def notify_process_completed(
        self,
        process_id: str,
        completion_report_path: str,
        duration_seconds: int
    ) -> None

    def notify_process_failed(
        self,
        process_id: str,
        error_message: str,
        phase: SDLCPhase
    ) -> None
```

**Example**:
```python
from src.communication.notification_system import NotificationSystem

notifier = NotificationSystem(config, working_dir)

notifier.notify_process_started("123", "Add Login Feature")
notifier.notify_process_completed("123", "/path/to/report.md", 3600)
```

---

## Code Examples

### Example 1: Complete Custom Workflow

```python
import asyncio
from pathlib import Path
from run_sdlc import SDLCFramework
from src.config.config_loader import ConfigLoader
from src.requirements.processor import RequirementsProcessor
from src.utils.logger import StructuredLogger

async def custom_workflow():
    # Initialize
    logger = StructuredLogger("CustomWorkflow")
    config = ConfigLoader.load_config("config/config.yaml")

    # Create requirements
    requirements_dir = Path(config.framework.working_directory) / "requirements"
    requirements_file = requirements_dir / "custom-001.txt"

    requirements_content = """Title: Custom Feature

## Description
This is a custom feature implementation.

## Requirements
- Requirement 1
- Requirement 2

## Success Criteria
- Criterion 1 validated
- Criterion 2 validated
"""
    requirements_file.write_text(requirements_content)

    # Process requirements
    processor = RequirementsProcessor()
    doc = processor.parse_file(str(requirements_file))

    logger.info("Requirements parsed", extra={
        "issue": doc.issue_number,
        "criteria_count": len(doc.success_criteria)
    })

    # Run SDLC
    framework = SDLCFramework()
    success = await framework.run_from_requirements_file(str(requirements_file))

    if success:
        logger.info("Process completed successfully")

        # Read completion report
        report_path = Path(config.framework.working_directory) / \
                      f"issues/issue-{doc.issue_number}-{doc.title}/completion-report.md"
        report = report_path.read_text()
        print(report)
    else:
        logger.error("Process failed")

asyncio.run(custom_workflow())
```

### Example 2: Batch Processing with Error Handling

```python
import asyncio
from pathlib import Path
from run_sdlc import SDLCFramework
from src.utils.logger import StructuredLogger

async def batch_process_with_retry():
    logger = StructuredLogger("BatchProcessor")
    framework = SDLCFramework()

    requirements_dir = Path("requirements")
    results = {}

    for req_file in requirements_dir.glob("*.txt"):
        issue_number = req_file.stem
        logger.info(f"Processing {issue_number}")

        max_retries = 3
        for attempt in range(max_retries):
            try:
                success = await framework.run_from_requirements_file(str(req_file))
                results[issue_number] = "success" if success else "failed"

                if success:
                    break
                elif attempt < max_retries - 1:
                    logger.warning(f"Attempt {attempt + 1} failed, retrying...")
                    await asyncio.sleep(60)  # Wait before retry
            except Exception as e:
                logger.error(f"Error processing {issue_number}: {e}")
                if attempt == max_retries - 1:
                    results[issue_number] = f"error: {str(e)}"

    # Summary
    print("\n=== Batch Processing Results ===")
    for issue, result in results.items():
        print(f"{issue}: {result}")

asyncio.run(batch_process_with_retry())
```

### Example 3: Process Monitoring

```python
import asyncio
from run_sdlc import SDLCFramework
from src.orchestration.process_state import ProcessStatePersistence

async def monitor_process(process_id: str):
    framework = SDLCFramework()
    persistence = ProcessStatePersistence(storage_dir="context_storage/process_states")

    while True:
        state = await persistence.load_state(process_id)

        if state is None:
            print(f"Process {process_id} not found")
            break

        print(f"\n=== Process {process_id} Status ===")
        print(f"Phase: {state.current_phase.value}")
        print(f"Updated: {state.updated_at}")
        print(f"Artifacts: {len(state.artifacts)}")
        print(f"Errors: {len(state.errors)}")

        if state.current_phase.value in ["completed", "failed"]:
            print(f"\nProcess {state.current_phase.value}")
            break

        await asyncio.sleep(10)  # Check every 10 seconds

asyncio.run(monitor_process("123"))
```

### Example 4: Custom Agent Integration

```python
from src.agents.base_agent import BaseAgent, Task, TaskResult
from src.config.config_loader import ConfigLoader
from src.agents.agent_factory import AgentFactory

class CustomDatabaseAgent(BaseAgent):
    """Custom agent for database operations"""

    async def handle_task(self, task: Task) -> TaskResult:
        self.logger.info(f"Handling task: {task.task_id}")

        # Custom logic for database tasks
        if task.task_type == "schema_migration":
            # Create migration
            migration = await self.create_migration(task.payload)

            return TaskResult(
                success=True,
                task_id=task.task_id,
                artifacts={"migration": migration["path"]},
                metadata={"tables_modified": len(migration["tables"])},
                errors=[],
                warnings=[]
            )

        return TaskResult(
            success=False,
            task_id=task.task_id,
            artifacts={},
            metadata={},
            errors=[f"Unknown task type: {task.task_type}"],
            warnings=[]
        )

    async def create_migration(self, payload):
        # Implementation...
        pass

# Register custom agent
config = ConfigLoader.load_config("config/config.yaml")
factory = AgentFactory(config, message_bus, context_manager)

# Add to factory
factory._agent_classes["database_expert"] = CustomDatabaseAgent
```

---

## Error Handling

All API methods may raise the following exceptions:

- `FileNotFoundError`: File or directory not found
- `ValueError`: Invalid parameter value
- `PermissionError`: Insufficient permissions
- `TimeoutError`: Operation timed out
- `RuntimeError`: General runtime error

Always wrap API calls in try/except:

```python
try:
    success = await framework.run_from_issue_number("123")
except FileNotFoundError as e:
    logger.error(f"Requirements file not found: {e}")
except TimeoutError as e:
    logger.error(f"Process timed out: {e}")
except Exception as e:
    logger.error(f"Unexpected error: {e}")
```

---

**Last Updated:** 2025-10-05
**Version:** 1.0.0
**For Support:** See `documentation/TROUBLESHOOTING.md`
