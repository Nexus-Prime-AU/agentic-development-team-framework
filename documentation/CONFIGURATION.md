# Autonomous SDLC Framework - Configuration Reference

**Version:** 1.0.0
**Last Updated:** 2025-10-05

## Table of Contents

1. [Overview](#overview)
2. [Configuration Files](#configuration-files)
3. [Framework Configuration](#framework-configuration)
4. [Git Configuration](#git-configuration)
5. [Agent Configuration](#agent-configuration)
6. [Logging Configuration](#logging-configuration)
7. [Notification Configuration](#notification-configuration)
8. [Rate Limiting Configuration](#rate-limiting-configuration)
9. [SDLC Phase Configuration](#sdlc-phase-configuration)
10. [Build Configuration](#build-configuration)
11. [Pull Request Configuration](#pull-request-configuration)
12. [Agent Mapping](#agent-mapping)
13. [Environment Variables](#environment-variables)
14. [Configuration Examples](#configuration-examples)

---

## Overview

The Autonomous SDLC Framework uses YAML configuration files for all settings. This allows easy customization without code changes.

### Configuration File Locations

```
config/
├── config.yaml              # Main framework configuration
└── agents_mapping.yaml      # Agent-to-role mappings
```

### Validation

Configuration is validated on startup. Invalid configuration will prevent the framework from starting with clear error messages.

```bash
# Validate configuration
python -c "from src.config.config_loader import ConfigLoader; ConfigLoader.load_config('config/config.yaml')"
```

---

## Configuration Files

### config.yaml

Main framework configuration with all system settings.

**Format**: YAML
**Encoding**: UTF-8
**Required**: Yes
**Default Location**: `config/config.yaml`

### agents_mapping.yaml

Maps agent definitions to SDLC roles.

**Format**: YAML
**Encoding**: UTF-8
**Required**: Yes
**Default Location**: `config/agents_mapping.yaml`

---

## Framework Configuration

Core framework settings.

### Configuration Block

```yaml
framework:
  working_directory: "/Users/shanespeering/Dev/dev team 1a"
  max_concurrent_processes: 10
  process_timeout_hours: 24
```

### Parameters

#### working_directory

**Type**: `string`
**Required**: Yes
**Default**: None

Absolute path to the framework working directory. All relative paths are resolved from here.

**Example**:
```yaml
framework:
  working_directory: "/Users/username/projects/myproject"
```

**Validation**:
- Must be an absolute path
- Directory must exist or be creatable
- Must have read/write permissions

#### max_concurrent_processes

**Type**: `integer`
**Required**: No
**Default**: `10`
**Range**: 1-100

Maximum number of SDLC processes that can run concurrently.

**Example**:
```yaml
framework:
  max_concurrent_processes: 5  # Limit to 5 concurrent processes
```

**Considerations**:
- Higher values: More throughput, higher resource usage
- Lower values: Reduced resource usage, slower throughput
- Recommended: 3-10 for typical systems

#### process_timeout_hours

**Type**: `integer`
**Required**: No
**Default**: `24`
**Range**: 1-168 (1 week)

Maximum time (in hours) a process can run before being automatically terminated.

**Example**:
```yaml
framework:
  process_timeout_hours: 12  # 12 hour timeout
```

**Use Cases**:
- Prevent runaway processes
- Enforce SLAs
- Resource management

---

## Git Configuration

Git integration settings for code implementation.

### Configuration Block

```yaml
git:
  default_branch: "main"
  feature_branch_prefix: "feature"
  commit_message_template: "[{issue_number}] {description}"
  auto_push: true
  handle_simple_conflicts: true
```

### Parameters

#### default_branch

**Type**: `string`
**Required**: No
**Default**: `"main"`

Default branch to create feature branches from.

**Example**:
```yaml
git:
  default_branch: "develop"  # Use develop branch
```

**Common Values**:
- `"main"` - Modern default
- `"master"` - Legacy default
- `"develop"` - GitFlow development branch

#### feature_branch_prefix

**Type**: `string`
**Required**: No
**Default**: `"feature"`

Prefix for feature branch names. Branch naming pattern: `{prefix}/{issue_number}-{description}`

**Example**:
```yaml
git:
  feature_branch_prefix: "sdlc"
```

**Results in branches like**:
- `sdlc/123-add-login`
- `sdlc/456-fix-bug`

---

## Project Configuration

**IMPORTANT**: New in v1.1 - Enables framework to work on external projects!

Settings for the target project where code will be generated. This allows the framework to operate on projects separate from where the framework is installed.

### Configuration Block

```yaml
project:
  repository_path: "/Users/you/Dev/your-project"
  source_directory: "src"
  test_directory: "tests"
  documentation_directory: "documentation"
```

### Parameters

#### repository_path

**Type**: `string`
**Required**: Yes
**Default**: None

Absolute path to the target Git repository where generated code will be written.

**Example**:
```yaml
project:
  repository_path: "/Users/you/Dev/my-app"
```

**Key Points**:
- Code generation happens in THIS directory, not framework directory
- Must be an absolute path
- Should be a Git repository (or will become one)
- Can be the same as `framework.working_directory` to work on framework itself

**Common Configurations**:

*Work on external project*:
```yaml
framework:
  working_directory: "/Users/you/frameworks/sdlc-agent"
project:
  repository_path: "/Users/you/projects/my-app"  # Different!
```

*Work on framework itself*:
```yaml
framework:
  working_directory: "/Users/you/frameworks/sdlc-agent"
project:
  repository_path: "/Users/you/frameworks/sdlc-agent"  # Same!
```

#### source_directory

**Type**: `string`
**Required**: No
**Default**: `"src"`

Directory within repository_path where source code should be generated (relative path).

**Example**:
```yaml
project:
  source_directory: "lib"  # Code goes to {repository_path}/lib/
```

**Common Values**:
- `"src"` - Standard for most projects
- `"lib"` - Common for libraries
- `"app"` - Common for Next.js/React apps
- `"packages/core/src"` - For monorepos

#### test_directory

**Type**: `string`
**Required**: No
**Default**: `"tests"`

Directory within repository_path where test files should be written (relative path).

**Example**:
```yaml
project:
  test_directory: "__tests__"  # Tests go to {repository_path}/__tests__/
```

**Common Values**:
- `"tests"` - Standard
- `"test"` - Alternative standard
- `"__tests__"` - Jest convention
- `"spec"` - RSpec-style

#### documentation_directory

**Type**: `string`
**Required**: No
**Default**: `"documentation"`

Directory within repository_path where generated documentation should be written (relative path).

**Example**:
```yaml
project:
  documentation_directory: "docs"
```

**Common Values**:
- `"docs"` - Standard
- `"documentation"` - Alternative
- `"wiki"` - For wiki-style docs

### File Separation

**Target Project** (repository_path):
- Generated source code
- Generated tests
- Project documentation
- Git history and branches

**Framework Directory** (working_directory):
- Requirements files
- Framework logs
- Screenshots for validation
- PRDs and task documentation
- Context storage

This separation keeps your project clean!

---

## Git Configuration

Git integration settings for code implementation.

#### commit_message_template

**Type**: `string`
**Required**: No
**Default**: `"[{issue_number}] {description}"`

Template for commit messages. Available variables:
- `{issue_number}` - Issue/process ID
- `{description}` - Commit description
- `{agent_name}` - Agent making the commit

**Examples**:
```yaml
# Jira-style
git:
  commit_message_template: "{issue_number}: {description}"
  # Results in: "PROJ-123: Implement login form"

# Conventional Commits
git:
  commit_message_template: "feat({issue_number}): {description}"
  # Results in: "feat(123): Implement login form"

# Simple
git:
  commit_message_template: "{description}"
  # Results in: "Implement login form"
```

#### auto_push

**Type**: `boolean`
**Required**: No
**Default**: `true`

Automatically push feature branches to remote after committing.

**Example**:
```yaml
git:
  auto_push: false  # Don't auto-push
```

**When to disable**:
- Testing locally
- Network restrictions
- Manual push workflow required

#### handle_simple_conflicts

**Type**: `boolean`
**Required**: No
**Default**: `true`

Automatically resolve simple merge conflicts (whitespace, formatting).

**Example**:
```yaml
git:
  handle_simple_conflicts: false  # Always require manual resolution
```

**Simple conflicts include**:
- Whitespace differences
- Import ordering
- Formatting changes

**Complex conflicts** (always manual):
- Logic changes
- Overlapping edits
- Architectural changes

---

## Agent Configuration

Agent system settings.

### Configuration Block

```yaml
agents:
  definitions_path: "/Users/shanespeering/.claude/agents"
  context_token_limit: 100000
  context_summarization_threshold: 0.8
```

### Parameters

#### definitions_path

**Type**: `string`
**Required**: Yes
**Default**: None

Absolute path to directory containing agent definition files.

**Example**:
```yaml
agents:
  definitions_path: "/Users/username/.claude/agents"
```

**Requirements**:
- Directory must exist
- Must contain .md files for each agent
- Must be readable

#### context_token_limit

**Type**: `integer`
**Required**: No
**Default**: `100000`
**Range**: 1000-200000

Maximum context size (in tokens) per agent.

**Example**:
```yaml
agents:
  context_token_limit: 150000  # Larger context
```

**Considerations**:
- Larger: More context retained, slower, higher API costs
- Smaller: Faster, cheaper, more frequent summarization
- Recommended: 80000-120000

#### context_summarization_threshold

**Type**: `float`
**Required**: No
**Default**: `0.8`
**Range**: 0.5-0.95

Trigger context summarization when this percentage of limit is reached.

**Example**:
```yaml
agents:
  context_summarization_threshold: 0.7  # Summarize at 70%
```

**Effects**:
- `0.7`: Earlier summarization, smaller contexts
- `0.9`: Later summarization, larger contexts

---

## Logging Configuration

Logging and observability settings.

### Configuration Block

```yaml
logging:
  level: "INFO"
  format: "json"
  rotation_size_mb: 100
  retention_days: 180
  console_output: true
```

### Parameters

#### level

**Type**: `string`
**Required**: No
**Default**: `"INFO"`
**Values**: `"DEBUG"`, `"INFO"`, `"WARNING"`, `"ERROR"`, `"CRITICAL"`

Minimum log level to record.

**Example**:
```yaml
logging:
  level: "DEBUG"  # Verbose logging for troubleshooting
```

**Level Descriptions**:
- `DEBUG`: Detailed diagnostic information
- `INFO`: General informational messages
- `WARNING`: Warning messages
- `ERROR`: Error messages
- `CRITICAL`: Critical failures

**Recommendations**:
- Development: `DEBUG`
- Production: `INFO`
- Troubleshooting: `DEBUG`

#### format

**Type**: `string`
**Required**: No
**Default**: `"json"`
**Values**: `"json"`, `"text"`

Log output format.

**Example**:
```yaml
logging:
  format: "text"  # Human-readable text format
```

**Format Comparison**:

**JSON**:
```json
{"timestamp": "2025-10-05T14:30:00Z", "level": "INFO", "message": "Process started"}
```

**Text**:
```
2025-10-05 14:30:00 INFO - Process started
```

**Recommendations**:
- JSON: Better for parsing, log aggregation
- Text: Better for human reading

#### rotation_size_mb

**Type**: `integer`
**Required**: No
**Default**: `100`
**Range**: 1-1000

Rotate log files when they reach this size (in megabytes).

**Example**:
```yaml
logging:
  rotation_size_mb: 50  # Rotate at 50MB
```

#### retention_days

**Type**: `integer`
**Required**: No
**Default**: `180`
**Range**: 1-365

Keep log files for this many days before automatic deletion.

**Example**:
```yaml
logging:
  retention_days: 90  # Keep logs for 90 days
```

#### console_output

**Type**: `boolean`
**Required**: No
**Default**: `true`

Also print logs to console (stdout/stderr).

**Example**:
```yaml
logging:
  console_output: false  # File logging only
```

---

## Notification Configuration

User notification settings.

### Configuration Block

```yaml
notifications:
  enabled: true
  channels:
    - file
  webhook_url: null
  email:
    enabled: false
    smtp_server: null
    from_address: null
    to_addresses: []
```

### Parameters

#### enabled

**Type**: `boolean`
**Required**: No
**Default**: `true`

Enable/disable all notifications.

**Example**:
```yaml
notifications:
  enabled: false  # Disable all notifications
```

#### channels

**Type**: `list[string]`
**Required**: No
**Default**: `["file"]`
**Values**: `"file"`, `"webhook"`, `"email"`

Notification delivery channels.

**Example**:
```yaml
notifications:
  channels:
    - file
    - webhook
```

**Channel Descriptions**:
- `file`: Write status to `logs/{ID}/status.txt`
- `webhook`: HTTP POST to configured URL
- `email`: Email notifications (requires SMTP)

#### webhook_url

**Type**: `string`
**Required**: No (required if `webhook` channel enabled)
**Default**: `null`

Webhook URL for notifications.

**Example**:
```yaml
notifications:
  webhook_url: "https://hooks.example.com/sdlc"
```

**Webhook Payload**:
```json
{
  "event_type": "process_completed",
  "process_id": "123",
  "issue_title": "Add Login Feature",
  "status": "success",
  "timestamp": "2025-10-05T15:45:00Z"
}
```

#### email.enabled

**Type**: `boolean`
**Required**: No
**Default**: `false`

Enable email notifications.

#### email.smtp_server

**Type**: `string`
**Required**: No (required if email enabled)
**Default**: `null`

SMTP server address and port.

**Example**:
```yaml
notifications:
  email:
    enabled: true
    smtp_server: "smtp.gmail.com:587"
```

#### email.from_address

**Type**: `string`
**Required**: No (required if email enabled)
**Default**: `null`

Email sender address.

**Example**:
```yaml
notifications:
  email:
    from_address: "sdlc@example.com"
```

#### email.to_addresses

**Type**: `list[string]`
**Required**: No
**Default**: `[]`

Email recipient addresses.

**Example**:
```yaml
notifications:
  email:
    to_addresses:
      - "team-lead@example.com"
      - "pm@example.com"
```

---

## Rate Limiting Configuration

API rate limiting settings to stay within Anthropic quotas.

### Configuration Block

```yaml
rate_limiting:
  requests_per_minute: 50
  requests_per_hour: 3000
  exponential_backoff_max_retries: 5
```

### Parameters

#### requests_per_minute

**Type**: `integer`
**Required**: No
**Default**: `50`
**Range**: 1-100

Maximum API requests per minute.

**Example**:
```yaml
rate_limiting:
  requests_per_minute: 40  # Conservative limit
```

**Anthropic Limits**:
- Standard: 50 req/min
- Pro: 100 req/min
- Enterprise: Custom

#### requests_per_hour

**Type**: `integer`
**Required**: No
**Default**: `3000`
**Range**: 100-10000

Maximum API requests per hour.

**Example**:
```yaml
rate_limiting:
  requests_per_hour: 5000  # Higher tier limit
```

#### exponential_backoff_max_retries

**Type**: `integer`
**Required**: No
**Default**: `5`
**Range**: 1-10

Maximum retry attempts when rate limited.

**Example**:
```yaml
rate_limiting:
  exponential_backoff_max_retries: 3  # Fewer retries
```

**Backoff Pattern**:
- Attempt 1: Wait 1 second
- Attempt 2: Wait 2 seconds
- Attempt 3: Wait 4 seconds
- Attempt 4: Wait 8 seconds
- Attempt 5: Wait 16 seconds

---

## SDLC Phase Configuration

Configure timeouts for each SDLC phase.

### Configuration Block

```yaml
sdlc_phases:
  - name: "requirements_processing"
    timeout_minutes: 10
  - name: "prd_generation"
    timeout_minutes: 60
  - name: "task_planning"
    timeout_minutes: 30
  - name: "implementation"
    timeout_minutes: 240
  - name: "code_review"
    timeout_minutes: 60
  - name: "test_creation"
    timeout_minutes: 120
  - name: "test_execution"
    timeout_minutes: 180
  - name: "validation"
    timeout_minutes: 30
```

### Phase Parameters

Each phase has:

#### name

**Type**: `string`
**Required**: Yes

Phase identifier. Must match internal phase names.

**Valid Names**:
- `requirements_processing`
- `prd_generation`
- `task_planning`
- `implementation`
- `code_review`
- `test_creation`
- `test_execution`
- `validation`

#### timeout_minutes

**Type**: `integer`
**Required**: Yes
**Range**: 1-1440 (24 hours)

Maximum time (in minutes) for this phase.

**Customization Examples**:

**Large Project**:
```yaml
sdlc_phases:
  - name: "implementation"
    timeout_minutes: 480  # 8 hours for complex features
```

**Quick Iterations**:
```yaml
sdlc_phases:
  - name: "prd_generation"
    timeout_minutes: 30  # Faster PRD generation
```

---

## Build Configuration

Build verification settings.

### Configuration Block

```yaml
build:
  enabled: true
  commands:
    - "npm install"
    - "npm run build"
  verify_no_errors: true
```

### Parameters

#### enabled

**Type**: `boolean`
**Required**: No
**Default**: `true`

Enable build verification after implementation.

**Example**:
```yaml
build:
  enabled: false  # Skip build verification
```

#### commands

**Type**: `list[string]`
**Required**: No (required if enabled)
**Default**: `[]`

Build commands to execute in sequence.

**Examples**:

**Node.js Project**:
```yaml
build:
  commands:
    - "npm install"
    - "npm run build"
```

**Python Project**:
```yaml
build:
  commands:
    - "pip install -r requirements.txt"
    - "python -m pytest"
```

**Rust Project**:
```yaml
build:
  commands:
    - "cargo build --release"
```

**Multi-Step**:
```yaml
build:
  commands:
    - "npm install"
    - "npm run lint"
    - "npm run test"
    - "npm run build"
```

#### verify_no_errors

**Type**: `boolean`
**Required**: No
**Default**: `true`

Fail if build commands exit with non-zero code.

**Example**:
```yaml
build:
  verify_no_errors: false  # Continue even if build fails
```

---

## Pull Request Configuration

Automatic pull request creation settings.

### Configuration Block

```yaml
pull_request:
  enabled: false
  default_reviewers: []
  auto_assign: true
  labels:
    - "automated-sdlc"
```

### Parameters

#### enabled

**Type**: `boolean`
**Required**: No
**Default**: `false`

Enable automatic PR creation.

**Example**:
```yaml
pull_request:
  enabled: true  # Auto-create PRs
```

**Requirements**:
- GitHub CLI (`gh`) installed
- Authenticated with GitHub
- Repository supports PRs

#### default_reviewers

**Type**: `list[string]`
**Required**: No
**Default**: `[]`

GitHub usernames to assign as reviewers.

**Example**:
```yaml
pull_request:
  default_reviewers:
    - "tech-lead"
    - "senior-developer"
```

#### auto_assign

**Type**: `boolean`
**Required**: No
**Default**: `true`

Automatically assign PR to default reviewers.

**Example**:
```yaml
pull_request:
  auto_assign: false  # Don't auto-assign reviewers
```

#### labels

**Type**: `list[string]`
**Required**: No
**Default**: `["automated-sdlc"]`

Labels to apply to created PRs.

**Example**:
```yaml
pull_request:
  labels:
    - "automated"
    - "needs-review"
    - "enhancement"
```

---

## Agent Mapping

Map agents to SDLC roles in `config/agents_mapping.yaml`.

### Configuration Format

```yaml
roles:
  role_name:
    agent_name: "AgentName"
    description: "Role description"
```

### Required Roles

```yaml
roles:
  product_specialist:
    agent_name: "Tanya"
    description: "Creates Product Requirements Documents from requirements"

  lead_developer:
    agent_name: "Cowboy"
    description: "Breaks down PRDs into engineering tasks and assigns work"

  developer:
    agent_name: "Cowboy"
    description: "Implements code changes based on assigned tasks"

  code_reviewer:
    agent_name: "Colin"
    description: "Reviews code for quality, security, and standards compliance"

  tester:
    agent_name: "Terry"
    description: "Creates comprehensive test cases and scenarios"

  qa_tester:
    agent_name: "Tony"
    description: "Executes tests, captures screenshots, validates success criteria"

  engineering_manager:
    agent_name: "Claude"
    description: "Orchestrates SDLC process and validates completion"
```

### Optional Specialized Agents

```yaml
specialized_agents:
  api_specialist:
    agent_name: "Adam"
    description: "API design and integration"

  ai_specialist:
    agent_name: "Alex"
    description: "AI/LLM integration tasks"

  payments_specialist:
    agent_name: "Phil"
    description: "Payment system integration"

  ui_designer:
    agent_name: "Darlene"
    description: "UI/UX design"

  ui_developer:
    agent_name: "Fiona"
    description: "Frontend implementation"
```

---

## Environment Variables

Configuration can be supplemented with environment variables.

### Required Variables

#### ANTHROPIC_API_KEY

**Required**: Yes
**Description**: Anthropic API key for Claude access

**Setup**:
```bash
export ANTHROPIC_API_KEY="sk-ant-your-key-here"

# Or in .env file:
echo "ANTHROPIC_API_KEY=sk-ant-your-key-here" > .env
```

### Optional Variables

#### SDLC_CONFIG_PATH

**Required**: No
**Default**: `config/config.yaml`
**Description**: Override config file location

**Setup**:
```bash
export SDLC_CONFIG_PATH="/path/to/custom-config.yaml"
```

#### SDLC_LOG_LEVEL

**Required**: No
**Default**: From config file
**Description**: Override log level

**Setup**:
```bash
export SDLC_LOG_LEVEL="DEBUG"
```

---

## Configuration Examples

### Example 1: Development Environment

```yaml
# config/config-dev.yaml
framework:
  working_directory: "/Users/dev/myproject"
  max_concurrent_processes: 3
  process_timeout_hours: 8

git:
  default_branch: "develop"
  auto_push: false  # Manual push for review

agents:
  context_token_limit: 80000  # Smaller for faster iteration

logging:
  level: "DEBUG"
  format: "text"
  console_output: true

notifications:
  enabled: false  # Quiet during development

build:
  enabled: true
  commands:
    - "npm run build:dev"

pull_request:
  enabled: false  # Manual PR creation
```

### Example 2: Production Environment

```yaml
# config/config-prod.yaml
framework:
  working_directory: "/opt/sdlc-framework"
  max_concurrent_processes: 10
  process_timeout_hours: 24

git:
  default_branch: "main"
  auto_push: true

agents:
  context_token_limit: 120000

logging:
  level: "INFO"
  format: "json"
  console_output: false

notifications:
  enabled: true
  channels:
    - file
    - webhook
  webhook_url: "https://hooks.company.com/sdlc"

build:
  enabled: true
  commands:
    - "npm ci"  # Clean install
    - "npm run lint"
    - "npm run test"
    - "npm run build"

pull_request:
  enabled: true
  default_reviewers:
    - "tech-lead"
    - "senior-dev"
  labels:
    - "automated-sdlc"
    - "needs-review"
```

### Example 3: CI/CD Integration

```yaml
# config/config-ci.yaml
framework:
  working_directory: "/workspace"
  max_concurrent_processes: 1  # One at a time in CI
  process_timeout_hours: 2  # Fast fail

git:
  default_branch: "main"
  auto_push: true

logging:
  level: "INFO"
  format: "json"

notifications:
  enabled: true
  channels:
    - webhook
  webhook_url: "${CI_WEBHOOK_URL}"  # From CI environment

build:
  enabled: true
  commands:
    - "npm ci"
    - "npm run build"
  verify_no_errors: true

pull_request:
  enabled: true
  auto_assign: true
```

---

## Validation Rules

### Configuration Validation

On startup, the framework validates:

1. **File Syntax**: Valid YAML
2. **Required Fields**: All required parameters present
3. **Type Checking**: Correct data types
4. **Range Validation**: Values within allowed ranges
5. **Path Validation**: Directories exist and are accessible
6. **Agent Mapping**: All required roles mapped

### Common Validation Errors

**Missing Required Field**:
```
Error: Missing required field 'working_directory' in framework configuration
```

**Invalid Type**:
```
Error: 'max_concurrent_processes' must be an integer, got string
```

**Out of Range**:
```
Error: 'context_token_limit' must be between 1000 and 200000, got 500
```

**Invalid Path**:
```
Error: working_directory '/nonexistent/path' does not exist
```

---

## Best Practices

### 1. Version Control

Store config files in version control:

```bash
git add config/config.yaml
git add config/agents_mapping.yaml
git commit -m "Add SDLC framework configuration"
```

### 2. Environment-Specific Configs

Use separate configs for different environments:

```
config/
├── config-dev.yaml
├── config-staging.yaml
├── config-prod.yaml
└── agents_mapping.yaml  # Usually same across environments
```

### 3. Secret Management

Never commit API keys:

```yaml
# ❌ DON'T DO THIS
anthropic:
  api_key: "sk-ant-..."

# ✅ DO THIS
# (API key from environment variable)
```

### 4. Documentation

Comment your configuration:

```yaml
framework:
  # Increased for large monorepo
  max_concurrent_processes: 15

  # Longer timeout for complex features
  process_timeout_hours: 48
```

### 5. Testing

Test configuration changes:

```bash
# Validate syntax
python -c "from src.config.config_loader import ConfigLoader; ConfigLoader.load_config('config/config.yaml')"

# Dry run
python run_sdlc.py --config config/config-new.yaml --dry-run
```

---

**Last Updated:** 2025-10-05
**Version:** 1.0.0
**For Troubleshooting:** See `documentation/TROUBLESHOOTING.md`
