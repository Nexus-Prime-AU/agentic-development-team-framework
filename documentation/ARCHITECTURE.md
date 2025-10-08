# Autonomous SDLC Framework - Architecture Documentation

**Version:** 1.0.0
**Last Updated:** 2025-10-05
**Status:** Production

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture Principles](#architecture-principles)
3. [System Components](#system-components)
4. [Data Flow](#data-flow)
5. [Agent System](#agent-system)
6. [Communication Architecture](#communication-architecture)
7. [State Management](#state-management)
8. [Context Management](#context-management)
9. [Error Handling](#error-handling)
10. [Security Considerations](#security-considerations)
11. [Performance Characteristics](#performance-characteristics)
12. [Scalability Design](#scalability-design)

---

## System Overview

The Autonomous SDLC Framework is a multi-agent system that orchestrates a complete Software Development Lifecycle from requirements to verified code. Built on the Anthropic Agent SDK, it coordinates specialized AI agents through a message-based architecture with intelligent context management.

### High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Interface Layer                       │
│  (Requirements Files, CLI, Programmatic API)                      │
└───────────────────────────────┬─────────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────────┐
│                    Orchestration Layer                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ SDLC Manager │  │ State        │  │ Phase        │          │
│  │ (Engineering │  │ Machine      │  │ Validator    │          │
│  │  Manager)    │  │              │  │              │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└───────────────────────────────┬─────────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────────┐
│                    Communication Layer                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Message Bus  │  │ State        │  │ Notification │          │
│  │              │  │ Transfer     │  │ System       │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└───────────────────────────────┬─────────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────────┐
│                        Agent Layer                                │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐          │
│  │ Product  │ │  Lead    │ │Developer │ │   Code   │          │
│  │Specialist│ │Developer │ │          │ │ Reviewer │          │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘          │
│  ┌──────────┐ ┌──────────┐ ┌──────────────────────┐          │
│  │  Tester  │ │    QA    │ │  Context Manager    │          │
│  │          │ │  Tester  │ │  (Per-Agent Ctx)    │          │
│  └──────────┘ └──────────┘ └──────────────────────┘          │
└───────────────────────────────┬─────────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────────┐
│                      Integration Layer                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Git Manager  │  │ Requirements │  │  Anthropic   │          │
│  │              │  │  Processor   │  │     API      │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└───────────────────────────────┬─────────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────────┐
│                      Persistence Layer                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ File System  │  │    Logs      │  │ Screenshots  │          │
│  │  (Artifacts) │  │              │  │              │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

### Design Philosophy

1. **Separation of Concerns**: Each component has a single, well-defined responsibility
2. **Message-Driven**: Agents communicate through an event bus, not direct calls
3. **Stateless Agents**: Agents don't maintain state between invocations (context is persisted)
4. **Fail-Safe**: Errors are caught, logged, and don't crash the system
5. **Observable**: Every action is logged and traceable

---

## Architecture Principles

### 1. Agent Specialization

Each SDLC role is handled by a specialized agent with domain expertise:

- **Product Specialist**: Requirements analysis and PRD creation
- **Lead Developer**: Task planning and architecture
- **Developer**: Code implementation
- **Code Reviewer**: Security and quality review
- **Tester**: Test case creation
- **QA Tester**: Test execution and validation
- **Engineering Manager**: Orchestration and final validation

**Rationale**: Specialized agents produce higher quality outputs in their domain than generalist agents.

### 2. Context Isolation

Each agent maintains its own isolated context to prevent the Engineering Manager from context overload:

```
Traditional Approach (Context Overflow):
Engineering Manager Context = All agents' context (500K+ tokens)

Autonomous SDLC Approach:
Engineering Manager Context = Orchestration only (~5K tokens)
+ Product Specialist Context = PRD work (~20K tokens)
+ Developer Context = Implementation (~40K tokens)
+ ... etc
```

**Rationale**: Distributing context prevents token limit errors and improves response quality.

### 3. Validation-First

Success criteria must be validated with screenshot evidence before declaring completion:

```
Code Complete → Tests Pass → Screenshots Captured → Validation → Approved
```

**Rationale**: Screenshot evidence prevents false positives and provides audit trail.

### 4. Message-Based Communication

Agents communicate through a message bus, not direct calls:

```
Agent A → Message Bus → Agent B
         (with payload)
```

**Rationale**: Loose coupling enables parallel execution, retry logic, and audit trails.

### 5. Idempotent Operations

Operations can be safely retried without side effects:

```
Create Branch (idempotent) → Check if exists first
Commit Changes (idempotent) → Only if uncommitted changes
Send Message (idempotent) → Deduplication by message ID
```

**Rationale**: Enables automatic retry on transient failures.

---

## System Components

### Configuration System

**Location**: `src/config/`

**Purpose**: Load, validate, and provide typed configuration

**Key Files**:
- `config_loader.py` - Configuration loading and validation
- `config.yaml` - Main framework configuration
- `agents_mapping.yaml` - Agent-to-role mappings

**Architecture**:

```python
@dataclass
class FrameworkConfig:
    working_directory: str
    max_concurrent_processes: int
    process_timeout_hours: int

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

**Design Decisions**:

1. **YAML Format**: Human-readable, widely supported
2. **Dataclasses**: Type safety and IDE autocomplete
3. **Validation on Load**: Fail fast with clear errors
4. **Environment Variable Override**: Allow runtime configuration

### Logging Infrastructure

**Location**: `src/utils/logger.py`

**Purpose**: Structured logging with audit trail and sensitive data masking

**Architecture**:

```python
class StructuredLogger:
    def __init__(self, name: str, process_id: Optional[str] = None)
    def info(message, extra={})
    def warning(message, extra={})
    def error(message, extra={})
    def audit(action, details={})  # Security-sensitive operations
```

**Features**:

1. **Structured JSON**: Every log entry is valid JSON
2. **Correlation IDs**: Track requests across components
3. **Sensitive Data Masking**: Auto-redact passwords, tokens, keys
4. **Per-Agent Logs**: Each agent has isolated log file
5. **Log Rotation**: Automatic size-based rotation
6. **Metrics Collection**: Performance data in `metrics.json`

**Log Structure**:

```json
{
  "timestamp": "2025-10-05T14:30:00.000Z",
  "level": "INFO",
  "logger": "SDLCManager",
  "correlation_id": "001",
  "message": "Phase transition complete",
  "from_phase": "prd_generation",
  "to_phase": "prd_complete",
  "duration_ms": 45000
}
```

### Requirements Processing

**Location**: `src/requirements/processor.py`

**Purpose**: Parse and validate requirements files

**Architecture**:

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

class RequirementsProcessor:
    def parse_file(path: str) -> RequirementsDocument
    def validate_requirements(doc) -> (bool, List[str])
    def extract_success_criteria(content) -> List[SuccessCriterion]
```

**Parsing Strategy**:

1. Extract issue number from filename
2. Parse title (first line or "Title:" section)
3. Extract sections by markdown headers
4. Identify success criteria (##  Success Criteria section)
5. Validate completeness (warnings for missing sections)

### Git Integration

**Location**: `src/git/git_manager.py`

**Purpose**: Manage Git operations for code implementation

**Architecture**:

```python
class GitManager:
    def create_branch(issue_number, description) -> str
    def commit_changes(message, files=None) -> str
    def push_branch(branch_name) -> bool
    def detect_conflicts() -> List[MergeConflict]
    def resolve_simple_conflicts() -> bool
    def get_diff(branch1, branch2) -> str
```

**Conflict Resolution Strategy**:

```
Detect Conflict → Analyze Type
                       │
            ┌──────────┴──────────┐
            │                     │
        Simple                Complex
    (formatting,           (logic changes,
     whitespace)           overlapping)
            │                     │
      Auto-resolve          Report to human
            │                     │
       Continue              Pause process
```

**Simple Conflicts**: Whitespace, formatting, imports
**Complex Conflicts**: Business logic, overlapping changes, architectural

### Message Bus

**Location**: `src/communication/message_bus.py`

**Purpose**: Route messages between agents

**Architecture**:

```python
class MessageBus:
    def publish(message: Message) -> str  # Returns message ID
    def subscribe(agent_name, handler) -> None
    def get_messages(agent_name) -> List[Message]
    def acknowledge(message_id) -> None

@dataclass
class Message:
    message_id: str
    timestamp: str
    sender_agent: str
    receiver_agent: str
    message_type: MessageType
    payload: Dict
    correlation_id: str
```

**Message Types**:
- `TASK_ASSIGNMENT` - Agent assigned a task
- `TASK_COMPLETE` - Agent completed task
- `TASK_FAILED` - Agent failed task
- `PHASE_TRANSITION` - SDLC phase changed
- `VALIDATION_REQUEST` - Requesting validation
- `VALIDATION_RESULT` - Validation outcome

**Delivery Guarantee**: At-least-once delivery with idempotent handlers

### State Transfer

**Location**: `src/communication/state_transfer.py`

**Purpose**: Transfer context between SDLC phases

**Architecture**:

```python
class StateTransferManager:
    def create_transfer(from_phase, to_phase, artifacts) -> StateTransfer
    def save_transfer(transfer) -> None
    def load_transfer(transfer_id) -> StateTransfer

@dataclass
class StateTransfer:
    transfer_id: str
    from_phase: SDLCPhase
    to_phase: SDLCPhase
    artifacts: Dict[str, str]  # artifact_type -> path
    context_summary: str  # Minimal context
    success_criteria: List[SuccessCriterion]
    metadata: Dict
```

**Design**: Transfer artifact references, not full content (avoid duplication)

### Notification System

**Location**: `src/communication/notification_system.py`

**Purpose**: Notify users of process events

**Architecture**:

```python
class NotificationSystem:
    def notify_process_started(process_id) -> None
    def notify_phase_transition(process_id, phase) -> None
    def notify_process_completed(process_id, report_path) -> None
    def notify_process_failed(process_id, error) -> None
```

**Channels**:
1. **File**: Write status to `logs/{ID}/status.txt`
2. **Webhook**: HTTP POST to configured URL
3. **Console**: Print to stdout (for CLI usage)

### Agent Factory

**Location**: `src/agents/agent_factory.py`

**Purpose**: Create and initialize agent instances

**Architecture**:

```python
class AgentFactory:
    def __init__(config, message_bus, context_manager)
    def create_agent(role: str) -> BaseAgent
    def get_agent(role: str) -> BaseAgent  # Get or create
    def list_available_roles() -> List[str]
```

**Agent Lifecycle**:

```
Load Definition → Parse Capabilities → Create Instance → Initialize Context
→ Register with Message Bus → Ready
```

### Agent Loader

**Location**: `src/agents/agent_loader.py`

**Purpose**: Load agent definitions from markdown files

**Architecture**:

```python
class AgentLoader:
    def load_agents(directory: str) -> Dict[str, AgentDefinition]
    def parse_agent_file(path: str) -> AgentDefinition

@dataclass
class AgentDefinition:
    name: str
    description: str
    capabilities: List[str]
    tools: List[str]
    instructions: str
```

**Parsing Strategy**:

1. Read markdown file from `/Users/shanespeering/.claude/agents/`
2. Extract name from filename or `Name:` field
3. Parse description, capabilities, tools sections
4. Load full instructions for agent behavior

---

## Data Flow

### End-to-End SDLC Process Flow

```
1. Requirements File Detection
   └─> RequirementsProcessor.parse_file()
       └─> Validate and extract success criteria
       └─> Trigger SDLCManager.start_process()

2. PRD Generation Phase
   └─> SDLCManager publishes TASK_ASSIGNMENT to Product Specialist
   └─> Product Specialist Agent:
       └─> Loads context from context_storage/
       └─> Generates PRD using Anthropic API
       └─> Saves PRD to issues/issue-NNN-title/PRD.md
       └─> Publishes TASK_COMPLETE message
   └─> SDLCManager validates PRD exists and is complete
   └─> Transition to TASK_PLANNING phase

3. Task Planning Phase
   └─> SDLCManager publishes TASK_ASSIGNMENT to Lead Developer
   └─> Lead Developer Agent:
       └─> Reads PRD
       └─> Analyzes requirements
       └─> Creates engineering tasks
       └─> Assigns tasks to appropriate agents
       └─> Saves to issues/issue-NNN-title/engineering-tasks.md
       └─> Publishes TASK_COMPLETE message
   └─> SDLCManager validates tasks exist
   └─> Transition to IMPLEMENTATION phase

4. Implementation Phase
   └─> SDLCManager publishes TASK_ASSIGNMENT to Developer
   └─> Developer Agent:
       └─> Creates feature branch via GitManager
       └─> Implements code changes
       └─> Runs build verification
       └─> Commits changes via GitManager
       └─> Pushes branch
       └─> Publishes TASK_COMPLETE message
   └─> SDLCManager validates code committed and build passes
   └─> Transition to CODE_REVIEW phase

5. Code Review Phase
   └─> SDLCManager publishes TASK_ASSIGNMENT to Code Reviewer
   └─> Code Reviewer Agent:
       └─> Fetches code diff via GitManager
       └─> Analyzes for security, quality, performance
       └─> Generates review feedback
       └─> Saves to issues/issue-NNN-title/code-review.md
       └─> If issues found: Request changes
       └─> If approved: Publishes TASK_COMPLETE
   └─> SDLCManager checks approval status
   └─> If changes requested: Return to IMPLEMENTATION
   └─> If approved: Transition to TEST_CREATION phase

6. Test Creation Phase
   └─> SDLCManager publishes TASK_ASSIGNMENT to Tester
   └─> Tester Agent:
       └─> Reads PRD and success criteria
       └─> Generates test cases
       └─> Creates Puppeteer tests for UI
       └─> Creates unit/integration tests
       └─> Measures code coverage
       └─> Saves test cases and coverage report
       └─> Publishes TASK_COMPLETE message
   └─> SDLCManager validates test coverage adequate
   └─> Transition to TEST_EXECUTION phase

7. Test Execution Phase
   └─> SDLCManager publishes TASK_ASSIGNMENT to QA Tester
   └─> QA Tester Agent:
       └─> Sets up test environment
       └─> Executes all test cases
       └─> Captures screenshots for each success criterion
       └─> Saves screenshots with metadata
       └─> Documents test results
       └─> Tears down test environment
       └─> Publishes TASK_COMPLETE message
   └─> SDLCManager validates all tests passed
   └─> Transition to VALIDATION phase

8. Validation Phase
   └─> SDLCManager (Engineering Manager):
       └─> Reviews all artifacts
       └─> Validates screenshot evidence
       └─> Confirms each success criterion met
       └─> Checks code review approval
       └─> Verifies build success
       └─> Generates completion report
       └─> Saves to issues/issue-NNN-title/completion-report.md
   └─> If all criteria met: Transition to COMPLETED
   └─> If gaps found: Document and request remediation

9. Completion
   └─> NotificationSystem.notify_process_completed()
   └─> Archive process state
   └─> Cleanup temporary files
   └─> Optional: Create pull request
```

### Context Flow

```
┌─────────────────────────────────────────────────────────────┐
│                   Engineering Manager Context                 │
│  (Minimal - Orchestration Only)                               │
│  - Current process state                                      │
│  - Current SDLC phase                                         │
│  - Phase completion status                                    │
│  - High-level metrics                                         │
│  (~5K tokens)                                                 │
└─────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┼───────────────┐
              │               │               │
┌─────────────▼────┐ ┌───────▼──────┐ ┌─────▼─────────┐
│ Product          │ │ Lead         │ │ Developer     │
│ Specialist Ctx   │ │ Developer    │ │ Context       │
│ - Requirements   │ │ Context      │ │ - Task        │
│ - PRD draft      │ │ - PRD        │ │ - Code        │
│ - Success        │ │ - Tasks      │ │ - Build log   │
│   criteria       │ │ - Deps       │ │ - Commits     │
│ (~20K tokens)    │ │ (~15K tokens)│ │ (~40K tokens) │
└──────────────────┘ └──────────────┘ └───────────────┘
```

Each agent context is:
1. **Isolated**: Stored in separate files
2. **Persisted**: Saved after each task
3. **Restorable**: Loaded on agent activation
4. **Summarizable**: Automatically condensed when large

---

## Agent System

### Base Agent Architecture

```python
class BaseAgent(ABC):
    def __init__(self, name, role, config, message_bus, context_manager):
        self.name = name
        self.role = role
        self.config = config
        self.message_bus = message_bus
        self.context_manager = context_manager
        self.logger = StructuredLogger(name)

    @abstractmethod
    async def handle_task(self, task: Task) -> TaskResult:
        """Handle assigned task - must be implemented by subclass"""
        pass

    async def execute_with_context(self, task: Task) -> TaskResult:
        """Load context, execute task, save context"""
        # Load agent context
        context = self.context_manager.load_context(self.name, task.process_id)

        # Execute task
        result = await self.handle_task(task)

        # Save updated context
        self.context_manager.save_context(self.name, task.process_id, context)

        return result
```

### Specialized Agent Implementations

#### Product Specialist Agent

```python
class ProductSpecialistAgent(BaseAgent):
    async def handle_task(self, task: Task) -> TaskResult:
        # Read requirements
        requirements = self.read_requirements_file(task.requirements_path)

        # Generate PRD using Anthropic API
        prd = await self.generate_prd(requirements)

        # Extract success criteria
        success_criteria = self.extract_success_criteria(prd)

        # Save PRD
        self.save_prd(task.process_id, prd)

        return TaskResult(
            success=True,
            artifacts={'prd': prd_path},
            metadata={'success_criteria_count': len(success_criteria)}
        )
```

#### Lead Developer Agent

```python
class LeadDeveloperAgent(BaseAgent):
    async def handle_task(self, task: Task) -> TaskResult:
        # Read PRD
        prd = self.read_prd(task.process_id)

        # Analyze and create tasks
        tasks = await self.create_engineering_tasks(prd)

        # Assign tasks to agents
        assignments = self.assign_tasks(tasks)

        # Save task breakdown
        self.save_task_breakdown(task.process_id, tasks, assignments)

        return TaskResult(
            success=True,
            artifacts={'tasks': tasks_path},
            metadata={'task_count': len(tasks)}
        )
```

#### Developer Agent

```python
class DeveloperAgent(BaseAgent):
    async def handle_task(self, task: Task) -> TaskResult:
        # Create feature branch
        branch = self.git_manager.create_branch(
            task.process_id,
            task.description
        )

        # Implement code
        changes = await self.implement_code(task)

        # Verify build
        build_success = self.verify_build()

        if not build_success:
            # Fix errors and retry
            build_success = await self.fix_and_rebuild()

        # Commit changes
        commit_hash = self.git_manager.commit_changes(
            f"[{task.process_id}] {task.description}",
            files=changes
        )

        # Push branch
        self.git_manager.push_branch(branch)

        return TaskResult(
            success=True,
            artifacts={'branch': branch, 'commit': commit_hash},
            metadata={'files_changed': len(changes)}
        )
```

### Anthropic API Integration

**Location**: `src/agents/anthropic_integration.py`

**Purpose**: Interface with Anthropic Claude API

**Architecture**:

```python
class AnthropicClient:
    def __init__(self, api_key: str, model: str = "claude-3-opus-20240229"):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        self.rate_limiter = RateLimiter()

    async def generate_completion(
        self,
        prompt: str,
        system_message: str = None,
        max_tokens: int = 4096,
        temperature: float = 0.7
    ) -> str:
        # Rate limiting
        await self.rate_limiter.acquire()

        # Call API
        response = await self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_message,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text
```

**Rate Limiting Strategy**:

```python
class RateLimiter:
    def __init__(self, requests_per_minute=50, requests_per_hour=3000):
        self.rpm = requests_per_minute
        self.rph = requests_per_hour
        self.minute_bucket = []
        self.hour_bucket = []

    async def acquire(self):
        # Clean old entries
        now = time.time()
        self.minute_bucket = [t for t in self.minute_bucket if now - t < 60]
        self.hour_bucket = [t for t in self.hour_bucket if now - t < 3600]

        # Check limits
        if len(self.minute_bucket) >= self.rpm:
            wait_time = 60 - (now - self.minute_bucket[0])
            await asyncio.sleep(wait_time)

        if len(self.hour_bucket) >= self.rph:
            wait_time = 3600 - (now - self.hour_bucket[0])
            await asyncio.sleep(wait_time)

        # Record request
        self.minute_bucket.append(now)
        self.hour_bucket.append(now)
```

---

## Communication Architecture

### Message Protocol

**Purpose**: Standardized communication between agents

**Message Structure**:

```python
@dataclass
class Message:
    message_id: str          # UUID
    timestamp: str           # ISO-8601
    sender_agent: str        # Agent name
    receiver_agent: str      # Target agent name
    message_type: MessageType
    payload: Dict            # Message-specific data
    correlation_id: str      # Process ID for tracking
    reply_to: Optional[str]  # For responses
```

**Message Types**:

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

### Publish/Subscribe Pattern

```python
# Publishing
message_bus.publish(Message(
    sender_agent="Lead Developer",
    receiver_agent="Developer",
    message_type=MessageType.TASK_ASSIGNMENT,
    payload={
        "task_id": "TASK-001",
        "description": "Implement login form",
        "acceptance_criteria": [...]
    },
    correlation_id="001"
))

# Subscribing
def handle_task_assignment(message: Message):
    task = Task.from_message(message)
    result = await agent.execute_with_context(task)
    # Publish completion
    message_bus.publish(...)

message_bus.subscribe("Developer", handle_task_assignment)
```

### State Transfer Protocol

**Purpose**: Hand off work between SDLC phases

**Transfer Package**:

```python
@dataclass
class StateTransfer:
    transfer_id: str
    from_phase: SDLCPhase
    to_phase: SDLCPhase
    artifacts: Dict[str, str]  # {artifact_type: file_path}
    context_summary: str       # Minimal context (not full)
    success_criteria: List[SuccessCriterion]
    metadata: Dict
```

**Example Transfer**:

```python
# From PRD Generation to Task Planning
transfer = StateTransfer(
    transfer_id="001-prd-to-planning",
    from_phase=SDLCPhase.PRD_COMPLETE,
    to_phase=SDLCPhase.TASK_PLANNING,
    artifacts={
        "prd": "issues/issue-001-login-feature/PRD.md",
        "requirements": "requirements/001.txt"
    },
    context_summary="User authentication feature with 4 success criteria",
    success_criteria=[...],
    metadata={"prd_sections": 8, "word_count": 2500}
)

state_transfer_manager.save_transfer(transfer)
```

---

## State Management

### SDLC State Machine

**Location**: `src/orchestration/state_machine.py`

**States**:

```python
class SDLCPhase(Enum):
    INITIALIZED = "initialized"
    PRD_GENERATION = "prd_generation"
    PRD_COMPLETE = "prd_complete"
    TASK_PLANNING = "task_planning"
    TASK_PLANNING_COMPLETE = "task_planning_complete"
    IMPLEMENTATION = "implementation"
    IMPLEMENTATION_COMPLETE = "implementation_complete"
    CODE_REVIEW = "code_review"
    CODE_REVIEW_COMPLETE = "code_review_complete"
    TEST_CREATION = "test_creation"
    TEST_CREATION_COMPLETE = "test_creation_complete"
    TEST_EXECUTION = "test_execution"
    TEST_EXECUTION_COMPLETE = "test_execution_complete"
    VALIDATION = "validation"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"
```

**Transitions**:

```python
ALLOWED_TRANSITIONS = {
    SDLCPhase.INITIALIZED: [SDLCPhase.PRD_GENERATION],
    SDLCPhase.PRD_GENERATION: [SDLCPhase.PRD_COMPLETE, SDLCPhase.FAILED],
    SDLCPhase.PRD_COMPLETE: [SDLCPhase.TASK_PLANNING],
    SDLCPhase.TASK_PLANNING: [SDLCPhase.TASK_PLANNING_COMPLETE, SDLCPhase.FAILED],
    SDLCPhase.TASK_PLANNING_COMPLETE: [SDLCPhase.IMPLEMENTATION],
    SDLCPhase.IMPLEMENTATION: [SDLCPhase.IMPLEMENTATION_COMPLETE, SDLCPhase.FAILED],
    SDLCPhase.IMPLEMENTATION_COMPLETE: [SDLCPhase.CODE_REVIEW],
    SDLCPhase.CODE_REVIEW: [SDLCPhase.CODE_REVIEW_COMPLETE, SDLCPhase.IMPLEMENTATION, SDLCPhase.FAILED],  # Can go back to impl
    SDLCPhase.CODE_REVIEW_COMPLETE: [SDLCPhase.TEST_CREATION],
    SDLCPhase.TEST_CREATION: [SDLCPhase.TEST_CREATION_COMPLETE, SDLCPhase.FAILED],
    SDLCPhase.TEST_CREATION_COMPLETE: [SDLCPhase.TEST_EXECUTION],
    SDLCPhase.TEST_EXECUTION: [SDLCPhase.TEST_EXECUTION_COMPLETE, SDLCPhase.FAILED],
    SDLCPhase.TEST_EXECUTION_COMPLETE: [SDLCPhase.VALIDATION],
    SDLCPhase.VALIDATION: [SDLCPhase.COMPLETED, SDLCPhase.FAILED],
    SDLCPhase.FAILED: [SDLCPhase.PAUSED],
    SDLCPhase.PAUSED: [],  # Manual intervention required
    SDLCPhase.COMPLETED: []  # Terminal state
}
```

**Validation Gates**:

Each transition can have a validator:

```python
def validate_prd_complete(process_state: ProcessState) -> (bool, List[str]):
    errors = []

    # Check PRD file exists
    prd_path = process_state.artifacts.get('prd')
    if not prd_path or not Path(prd_path).exists():
        errors.append("PRD file not found")

    # Check PRD has required sections
    if prd_path:
        prd_content = Path(prd_path).read_text()
        required = ['Goals', 'User Personas', 'Functional Requirements']
        for section in required:
            if section not in prd_content:
                errors.append(f"PRD missing section: {section}")

    return len(errors) == 0, errors
```

### Process State

**Location**: `src/orchestration/process_state.py`

**Structure**:

```python
@dataclass
class ProcessState:
    process_id: str           # Issue number
    current_phase: SDLCPhase
    phase_history: List[SDLCPhase]
    artifacts: Dict[str, str] # {artifact_type: path}
    checkpoints: List[Dict]   # State snapshots
    metadata: Dict            # Process-specific data
    created_at: str
    updated_at: str
    errors: List[str]
```

**Persistence**:

```python
# Save state
await process_persistence.save_state(process_state)
# Saves to: context_storage/process_states/{process_id}.json

# Load state
process_state = await process_persistence.load_state(process_id)

# Create checkpoint (before risky operation)
checkpoint = process_state.create_checkpoint()
process_state.checkpoints.append(checkpoint)

# Restore from checkpoint (on failure)
process_state = ProcessState.from_checkpoint(checkpoint)
```

---

## Context Management

### Per-Agent Context Isolation

**Purpose**: Prevent context overflow by giving each agent its own context

**Architecture**:

```
context_storage/{PROCESS_ID}/
├── product_specialist.json    # ~20K tokens
├── lead_developer.json        # ~15K tokens
├── developer.json             # ~40K tokens
├── code_reviewer.json         # ~25K tokens
├── tester.json                # ~20K tokens
└── qa_tester.json             # ~30K tokens

Total distributed: ~150K tokens
vs. single context: 150K tokens (would overflow)
```

**Context Manager**:

```python
class ContextManager:
    def load_context(agent_name: str, process_id: str) -> Dict:
        path = f"context_storage/{process_id}/{agent_name}.json"
        if path.exists():
            return json.loads(path.read_text())
        return {}

    def save_context(agent_name: str, process_id: str, context: Dict):
        path = f"context_storage/{process_id}/{agent_name}.json"
        path.write_text(json.dumps(context, indent=2))

    def get_context_size(context: Dict) -> int:
        # Estimate token count
        text = json.dumps(context)
        return len(text) // 4  # Rough estimate: 4 chars = 1 token
```

### Context Summarization

**Purpose**: Compress context when approaching token limits

**Strategy**:

```python
async def summarize_context(context: Dict, max_tokens: int) -> Dict:
    current_size = get_context_size(context)

    if current_size < max_tokens * 0.8:
        return context  # No summarization needed

    # Identify what to keep in full
    critical_data = {
        'current_task': context['current_task'],
        'recent_decisions': context['recent_decisions'][-5:],
        'active_artifacts': context['active_artifacts']
    }

    # Summarize history
    history = context.get('history', [])
    history_summary = await generate_summary(history)

    return {
        **critical_data,
        'history_summary': history_summary,
        'full_history_archived': True
    }
```

**Triggers**:

- Context size reaches 80% of limit (80K of 100K tokens)
- Before agent starts a new major task
- After completing a phase (archive phase-specific details)

---

## Error Handling

### Error Detection and Classification

**Categories**:

1. **Critical**: Process cannot continue (build failure, API errors)
2. **High**: Significant issue (code review rejection, test failures)
3. **Medium**: Issue that should be addressed (warnings)
4. **Low**: Minor issues (style, suggestions)

**Error Handling Flow**:

```
Error Occurs → Detect & Classify → Log & Document → Attempt Recovery
                                                            │
                                               ┌────────────┴────────────┐
                                               │                         │
                                          Recoverable                 Not Recoverable
                                               │                         │
                                          Retry Logic                Pause Process
                                               │                         │
                                          Success                    Notify User
                                               │                         │
                                           Continue              Document & Save
```

**Error Recovery Strategies**:

```python
class ErrorRecovery:
    async def handle_error(error: Exception, context: Dict) -> RecoveryResult:
        # Classify error
        category = classify_error(error)

        if category == ErrorCategory.TRANSIENT:
            # Retry with exponential backoff
            return await retry_with_backoff(error, context)

        elif category == ErrorCategory.RESOURCE:
            # Wait for resources
            await asyncio.sleep(60)
            return await retry_once(error, context)

        elif category == ErrorCategory.INVALID_STATE:
            # Restore from checkpoint
            return await restore_from_checkpoint(context)

        elif category == ErrorCategory.FATAL:
            # Cannot recover - pause process
            return RecoveryResult(
                success=False,
                action=RecoveryAction.PAUSE,
                message="Manual intervention required"
            )
```

### Retry Logic

**Exponential Backoff**:

```python
async def retry_with_backoff(
    operation: Callable,
    max_retries: int = 5,
    base_delay: float = 1.0
):
    for attempt in range(max_retries):
        try:
            return await operation()
        except Exception as e:
            if attempt == max_retries - 1:
                raise  # Final attempt failed

            delay = base_delay * (2 ** attempt)  # Exponential
            await asyncio.sleep(delay)
```

---

## Security Considerations

### API Key Management

- **Never in Config Files**: API keys from environment variables only
- **Environment Variables**: `ANTHROPIC_API_KEY`
- **Secure Storage**: Use system keychain when possible
- **Rotation**: Support key rotation without restart

### Sensitive Data Handling

**Automatic Redaction**:

```python
SENSITIVE_PATTERNS = [
    r'password\s*=\s*["\']([^"\']+)["\']',
    r'api_key\s*=\s*["\']([^"\']+)["\']',
    r'secret\s*=\s*["\']([^"\']+)["\']',
    r'token\s*=\s*["\']([^"\']+)["\']'
]

def mask_sensitive_data(text: str) -> str:
    for pattern in SENSITIVE_PATTERNS:
        text = re.sub(pattern, r'\1=***REDACTED***', text)
    return text
```

### Code Review Security Checks

The Code Reviewer agent specifically checks for:

- Hardcoded credentials
- SQL injection vulnerabilities
- XSS vulnerabilities
- CSRF protection
- Input validation
- Authentication/authorization issues
- Insecure cryptography
- Path traversal issues

### Audit Trail

All security-sensitive operations logged:

```python
logger.audit(
    action="code_commit",
    details={
        "process_id": "001",
        "branch": "feature/001-login",
        "commit_hash": "abc123",
        "files_changed": ["src/auth.py"],
        "reviewer": "Colin"
    }
)
```

---

## Performance Characteristics

### Typical Execution Times

Based on average feature implementation:

| Phase | Typical Duration | Notes |
|-------|-----------------|-------|
| PRD Generation | 5-10 minutes | Depends on requirements complexity |
| Task Planning | 3-5 minutes | Linear with number of tasks |
| Implementation | 30-90 minutes | Highly variable by feature size |
| Code Review | 4-8 minutes | Includes static analysis |
| Test Creation | 10-20 minutes | Depends on coverage target |
| Test Execution | 5-15 minutes | Depends on test count |
| Validation | 2-5 minutes | Screenshot review |
| **Total** | **~1-2.5 hours** | For typical feature |

### Resource Utilization

**CPU**: Low (mostly API calls, not compute-intensive)
**Memory**: ~500MB per concurrent process
**Disk**: ~100MB per completed process (logs + artifacts)
**Network**: ~50-100 API calls per process

### Bottlenecks

1. **Anthropic API Rate Limits**: 50 req/min, 3000 req/hour
2. **Test Execution**: Puppeteer tests can be slow
3. **Build Verification**: npm/cargo build times

### Optimization Strategies

1. **Parallel Execution**: Run independent tasks concurrently
2. **Caching**: Cache build artifacts, dependencies
3. **Context Summarization**: Reduce token usage
4. **Batch API Calls**: Combine when possible

---

## Scalability Design

### Concurrent Processes

**Supported**: Up to 10 concurrent SDLC processes

**Isolation**:
- Separate process state files
- Separate log directories
- Separate context storage
- Separate Git branches

**Limit Configuration**:

```yaml
framework:
  max_concurrent_processes: 10
```

### Horizontal Scaling (Future)

Could be extended to run on multiple machines:

```
Load Balancer
      │
      ├── Worker Node 1 (processes 1-5)
      ├── Worker Node 2 (processes 6-10)
      └── Worker Node 3 (processes 11-15)
      │
  Shared Storage (NFS/S3)
      ├── context_storage/
      ├── logs/
      └── artifacts/
```

### Database Integration (Future)

Currently file-based, could move to database:

- **Process State**: PostgreSQL for ACID compliance
- **Message Queue**: Redis for pub/sub
- **Artifacts**: S3 for scalable storage
- **Logs**: Elasticsearch for searchable logs

---

## Design Decisions and Trade-offs

### File-Based vs Database

**Decision**: File-based persistence
**Rationale**: Simpler deployment, no DB dependency
**Trade-off**: Less query capability, manual archiving

### Synchronous vs Asynchronous

**Decision**: Async/await throughout
**Rationale**: Better concurrency for I/O-heavy operations
**Trade-off**: More complex code, async/await everywhere

### Message Bus vs Direct Calls

**Decision**: Message bus for agent communication
**Rationale**: Loose coupling, audit trail, retry capability
**Trade-off**: More overhead, slightly slower

### Context Isolation vs Shared

**Decision**: Per-agent context isolation
**Rationale**: Prevent context overflow, better scalability
**Trade-off**: Requires state transfer between agents

### JSON vs Binary Logs

**Decision**: JSON-formatted logs
**Rationale**: Human-readable, programmatically parseable
**Trade-off**: Larger file sizes than binary

---

## Future Enhancements

### Short-Term

1. **Parallel Task Execution**: Run independent tasks concurrently
2. **Pull Request Integration**: Auto-create PRs with descriptions
3. **More Agent Types**: Database specialist, DevOps, etc.
4. **Enhanced Metrics**: More detailed performance tracking

### Medium-Term

1. **Web UI**: Visual process monitoring dashboard
2. **Database Backend**: Move from files to PostgreSQL
3. **Distributed Execution**: Multi-node workers
4. **Advanced Recovery**: Automatic recovery from more failure types

### Long-Term

1. **Learning System**: Improve based on past executions
2. **Cost Optimization**: Minimize API calls intelligently
3. **Integration Plugins**: Jira, GitHub, Slack, etc.
4. **Multi-Repository**: Coordinate changes across repos

---

**Last Updated**: 2025-10-05
**Version**: 1.0.0
**Status**: Production-Ready
**Maintainer**: Dev Team 1a
