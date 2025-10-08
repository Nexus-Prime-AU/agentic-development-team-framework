# Project Structure - Autonomous SDLC Framework

**Complete directory and file structure for the framework**

```
/Users/shanespeering/Dev/dev team 1a/
│
├── 📁 config/                                    # Framework Configuration
│   ├── config.yaml                              # Main configuration (68 lines)
│   └── agents_mapping.yaml                      # Agent-to-role mappings (47 lines)
│
├── 📁 src/                                       # Source Code
│   ├── __init__.py                              # Package initialization
│   │
│   ├── 📁 config/                               # Configuration System ✅
│   │   ├── __init__.py
│   │   └── config_loader.py                     # Config loading & validation (288 lines)
│   │
│   ├── 📁 utils/                                # Utility Functions ✅
│   │   ├── __init__.py
│   │   └── logger.py                            # Structured logging (424 lines)
│   │
│   ├── 📁 requirements/                         # Requirements Processing ✅
│   │   ├── __init__.py
│   │   └── processor.py                         # Requirements parser (350 lines)
│   │
│   ├── 📁 git/                                  # Git Integration ✅
│   │   ├── __init__.py
│   │   └── git_manager.py                       # Git operations (519 lines)
│   │
│   ├── 📁 agents/                               # Agent Wrappers (Phase 2)
│   │   └── __init__.py                          # Coming in Phase 2
│   │
│   ├── 📁 orchestration/                        # SDLC Orchestration (Phase 3)
│   │   └── __init__.py                          # Coming in Phase 3
│   │
│   ├── 📁 context/                              # Context Management (Phase 4)
│   │   └── __init__.py                          # Coming in Phase 4
│   │
│   └── 📁 communication/                        # Inter-Agent Messaging (Phase 2)
│       └── __init__.py                          # Coming in Phase 2
│
├── 📁 requirements/                              # Input Requirements Files
│   └── .gitkeep                                 # Preserves directory structure
│   └── {ISSUE_NUMBER}.txt                       # User places requirements here
│
├── 📁 logs/                                      # Process Execution Logs
│   ├── .gitkeep
│   └── {ISSUE_NUMBER}/                          # Per-issue log directory
│       ├── process.log                          # Consolidated process log
│       ├── errors.log                           # Error-specific log
│       ├── {AGENT_NAME}.log                     # Agent-specific logs
│       └── metrics.json                         # Performance metrics
│
├── 📁 documentation/                             # Generated Documentation
│   └── .gitkeep                                 # Generated SDLC docs go here
│
├── 📁 tests/                                     # Generated Test Artifacts
│   ├── .gitkeep
│   └── {ISSUE_NUMBER}/                          # Per-issue test directory
│       └── *.test.py                            # Generated test files
│
├── 📁 screenshots/                               # Success Criteria Screenshots
│   ├── .gitkeep
│   └── {ISSUE_NUMBER}/                          # Per-issue screenshots
│       ├── success-criterion-001-{desc}.png     # Screenshot evidence
│       └── success-criterion-001-{desc}.json    # Screenshot metadata
│
├── 📁 context_storage/                           # Agent Context Persistence
│   ├── .gitkeep
│   └── {ISSUE_NUMBER}/                          # Per-issue context
│       ├── product_specialist.json              # Product Specialist context
│       ├── lead_developer.json                  # Lead Developer context
│       ├── developer.json                       # Developer context
│       ├── code_reviewer.json                   # Code Reviewer context
│       ├── tester.json                          # Tester context
│       ├── qa_tester.json                       # QA Tester context
│       └── engineering_manager.json             # Engineering Manager context
│
├── 📁 issues/                                    # Issue-Specific Artifacts
│   ├── .gitkeep
│   └── issue-{NUMBER}-{TITLE}/                  # Per-issue directory
│       ├── PRD.md                               # Product Requirements Document
│       ├── engineering-tasks.md                 # Task breakdown
│       ├── code-review.md                       # Code review feedback
│       ├── test-cases.md                        # Test case documentation
│       ├── test-results.md                      # Test execution results
│       ├── completion-report.md                 # Final completion report
│       ├── architecture.md                      # Architecture documentation
│       ├── phase-1-completion-summary.md        # Phase summaries
│       └── error-report.md                      # Error reports (if any)
│
├── 📁 templates/                                 # Documentation Templates
│   └── .gitkeep                                 # Reusable templates
│
├── 📄 requirements.txt                           # Python Dependencies (47 lines)
├── 📄 .gitignore                                 # Git ignore patterns (69 lines)
├── 📄 .env                                       # Environment variables (not committed)
│
├── 📄 README.md                                  # Main Documentation (347 lines)
├── 📄 QUICKSTART.md                              # Quick Start Guide (236 lines)
├── 📄 IMPLEMENTATION_SUMMARY.md                  # Implementation summary
├── 📄 PROJECT_STRUCTURE.md                       # This file
│
├── 📄 CLAUDE.md                                  # Team management instructions
└── 📄 prompt.txt                                 # Original project requirements

```

## Directory Breakdown

### Source Code (`src/`)

| Module | Status | Purpose | Lines |
|--------|--------|---------|-------|
| `config/` | ✅ Phase 1 | Configuration loading and validation | 288 |
| `utils/` | ✅ Phase 1 | Logging and utility functions | 424 |
| `requirements/` | ✅ Phase 1 | Requirements file processing | 350 |
| `git/` | ✅ Phase 1 | Git operations and conflict handling | 519 |
| `agents/` | ⏳ Phase 2 | Agent wrappers for SDLC roles | TBD |
| `orchestration/` | ⏳ Phase 3 | SDLC process orchestration | TBD |
| `context/` | ⏳ Phase 4 | Context management and summarization | TBD |
| `communication/` | ⏳ Phase 2 | Inter-agent messaging protocols | TBD |

**Total Implemented**: ~1,581 lines of production Python

### Runtime Directories

| Directory | Purpose | Gitignored | Created By |
|-----------|---------|------------|------------|
| `requirements/` | Input files from users | Yes (content) | Manual |
| `logs/` | Process execution logs | Yes (content) | Framework |
| `documentation/` | Generated docs | Yes (content) | Framework |
| `tests/` | Generated test artifacts | Yes (content) | Framework |
| `screenshots/` | Success criteria evidence | Yes (content) | Framework |
| `context_storage/` | Agent context persistence | Yes (content) | Framework |
| `issues/` | Issue-specific artifacts | No (reviewed) | Framework |
| `templates/` | Reusable templates | No | Manual |

### Configuration Files

| File | Purpose | Format | Lines |
|------|---------|--------|-------|
| `config.yaml` | Main framework settings | YAML | 68 |
| `agents_mapping.yaml` | Agent role assignments | YAML | 47 |
| `.env` | API keys and secrets | ENV | User |
| `.gitignore` | Git ignore patterns | Text | 69 |
| `requirements.txt` | Python dependencies | Text | 47 |

### Documentation Files

| File | Purpose | Lines |
|------|---------|-------|
| `README.md` | Main project documentation | 347 |
| `QUICKSTART.md` | Quick start guide | 236 |
| `IMPLEMENTATION_SUMMARY.md` | Phase 1 summary | 522 |
| `PROJECT_STRUCTURE.md` | This file | ~350 |
| `issues/.../architecture.md` | Architecture docs | 589 |
| `issues/.../phase-1-completion-summary.md` | Detailed summary | 712 |

**Total Documentation**: ~2,756+ lines

## File Naming Conventions

### Requirements Files
```
requirements/{ISSUE_NUMBER}.txt
requirements/issue-{NUMBER}.txt

Examples:
  requirements/001.txt
  requirements/issue-123.txt
```

### Issue Directories
```
issues/issue-{NUMBER}-{SLUG}/

Examples:
  issues/issue-001-autonomous-sdlc-framework/
  issues/issue-123-user-authentication/
```

### Log Files
```
logs/{ISSUE_NUMBER}/process.log
logs/{ISSUE_NUMBER}/errors.log
logs/{ISSUE_NUMBER}/{AGENT_NAME}.log
logs/{ISSUE_NUMBER}/metrics.json

Examples:
  logs/001/process.log
  logs/001/product_specialist.log
```

### Context Files
```
context_storage/{ISSUE_NUMBER}/{AGENT_NAME}.json

Examples:
  context_storage/001/developer.json
  context_storage/123/code_reviewer.json
```

### Screenshot Files
```
screenshots/{ISSUE_NUMBER}/success-criterion-{N}-{DESCRIPTION}.png
screenshots/{ISSUE_NUMBER}/success-criterion-{N}-{DESCRIPTION}.json

Examples:
  screenshots/001/success-criterion-001-user-login-works.png
  screenshots/001/success-criterion-001-user-login-works.json
```

## Size Statistics

### Code
- **Source Files**: 4 modules (Python)
- **Total Lines**: ~1,581 lines
- **Configuration**: ~115 lines (YAML)
- **Documentation**: ~2,756+ lines (Markdown)

### Directories
- **Root Directories**: 8 main directories
- **Source Subdirectories**: 8 module directories
- **Total**: 16+ directories

### Files Created
- **Source Code**: 4 Python modules + 8 `__init__.py` files
- **Configuration**: 2 YAML files
- **Documentation**: 6 Markdown files
- **Project Files**: 2 files (requirements.txt, .gitignore)
- **Total**: 22+ files

## Import Paths

### Configuration
```python
from src.config.config_loader import load_config, load_agent_mapping
from src.config.config_loader import Config, ConfigLoader
```

### Logging
```python
from src.utils.logger import get_logger, StructuredLogger, ProcessLogger
```

### Requirements
```python
from src.requirements.processor import RequirementsProcessor
from src.requirements.processor import RequirementsDocument, SuccessCriterion
from src.requirements.processor import RequirementsValidator
```

### Git
```python
from src.git.git_manager import GitManager, GitConfig
from src.git.git_manager import MergeConflict, ConflictComplexity
```

## Key Design Patterns

### 1. Separation by Issue Number
All runtime artifacts organized by issue:
- `logs/{ISSUE_NUMBER}/`
- `context_storage/{ISSUE_NUMBER}/`
- `screenshots/{ISSUE_NUMBER}/`
- `issues/issue-{NUMBER}-{TITLE}/`

### 2. Agent Isolation
Each agent maintains separate:
- Log file: `logs/{ISSUE_NUMBER}/{AGENT_NAME}.log`
- Context file: `context_storage/{ISSUE_NUMBER}/{AGENT_NAME}.json`

### 3. Configuration Hierarchy
```
config.yaml (main settings)
  ├─> framework settings
  ├─> git settings
  ├─> agent settings
  ├─> logging settings
  └─> ...

agents_mapping.yaml (role assignments)
  └─> roles → agent_name mapping
```

### 4. Structured Artifacts
Each issue generates structured artifacts:
```
issues/issue-{N}-{title}/
  ├─> PRD.md (requirements)
  ├─> engineering-tasks.md (planning)
  ├─> code-review.md (quality)
  ├─> test-*.md (validation)
  └─> completion-report.md (final)
```

## Access Patterns

### Reading Configuration
```python
from src.config.config_loader import load_config
config = load_config()
print(config.framework.working_directory)
```

### Creating Logs
```python
from src.utils.logger import ProcessLogger
logger = ProcessLogger("123", Path("logs"))
logger.process_logger.info("Process started")
```

### Parsing Requirements
```python
from src.requirements.processor import RequirementsProcessor
processor = RequirementsProcessor(Path("requirements"))
req_doc = processor.parse_file(Path("requirements/123.txt"))
```

### Git Operations
```python
from src.git.git_manager import GitManager, GitConfig
git_config = GitConfig(repository_path=Path("/path/to/repo"))
git = GitManager(git_config)
branch = git.create_feature_branch("123", "feature-description")
```

## Growth Projections

### Phase 2 (Agent Integration)
- New files: ~8-12 (agent wrappers, communication)
- Lines of code: +2,000-3,000
- Documentation: +500-1,000 lines

### Phase 3 (Orchestration)
- New files: ~6-8 (orchestrator, state machine)
- Lines of code: +1,500-2,000
- Documentation: +400-600 lines

### Phase 4 (Context & Error Handling)
- New files: ~6-8 (context manager, error handlers)
- Lines of code: +1,200-1,800
- Documentation: +300-500 lines

### Phase 5 (Testing)
- New files: ~20-30 (test files)
- Lines of code: +2,000-3,000
- Documentation: +800-1,200 lines

### Final Framework (All Phases)
- **Estimated Total Files**: ~70-90
- **Estimated Total Code**: ~8,000-11,000 lines
- **Estimated Total Docs**: ~5,000-7,000 lines

---

**Structure Version**: 1.0
**Framework Version**: 1.0.0 (Phase 1 Complete)
**Last Updated**: 2025-10-05
**Status**: Foundation Complete ✅
