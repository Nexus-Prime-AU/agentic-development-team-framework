# Repository Path Configuration - Fixed

**Date**: October 6, 2025
**Status**: ✅ Complete

## Issue

The framework was incorrectly writing all outputs (PRDs, tasks, code, tests, screenshots) to the framework's working directory instead of the configured `repository_path`.

## Root Cause

All agents were using relative paths like `Path("issues")` or `Path("screenshots")` which created directories in the current working directory instead of the target repository.

## Configuration

The framework has two separate directories:
- **Working Directory** (`/Users/shanespeering/Dev/dev team 1a`): Framework execution, logs
- **Repository Path** (`/Users/shanespeering/Dev/tripflare`): All project outputs

## Fixes Applied

### 1. ProductSpecialistAgent ✅
**Fixed**: PRD generation now writes to `{repository_path}/issues/{issue-name}/PRD.md`

```python
base_path = Path(self.git_manager.config.repository_path) if self.git_manager else Path.cwd()
issue_dir = base_path / "issues" / issue_dir_name
```

### 2. LeadDeveloperAgent ✅
**Fixed**: Engineering tasks now write to `{repository_path}/issues/{issue-name}/engineering-tasks.md`

```python
base_path = Path(self.git_manager.config.repository_path) if self.git_manager else Path.cwd()
issue_dir = base_path / "issues" / issue_dir_name
```

### 3. DeveloperAgent ✅
**Fixed**: Code files now write to `{repository_path}/{file_path}`

```python
base_path = Path(self.git_manager.config.repository_path) if self.git_manager else Path.cwd()
file_path = base_path / file_spec['path']
```

### 4. CodeReviewerAgent ✅
**Fixed**: Code reviews now write to `{repository_path}/issues/{issue-name}/code-review.md`

```python
base_path = Path(self.git_manager.config.repository_path) if self.git_manager else Path.cwd()
issue_dir = base_path / "issues" / issue_dir_name
```

### 5. TesterAgent ✅
**Fixed**: Test cases and scripts now write to:
- Test docs: `{repository_path}/issues/{issue-name}/test-cases.md`
- Test scripts: `{repository_path}/tests/{issue_number}/`

```python
base_path = Path(self.git_manager.config.repository_path) if self.git_manager else Path.cwd()
issue_dir = base_path / "issues" / issue_dir_name
tests_dir = base_path / "tests" / issue_number
```

### 6. QAAgent ✅
**Fixed**: Screenshots and results now write to:
- Screenshots: `{repository_path}/screenshots/{issue_number}/`
- Results: `{repository_path}/issues/{issue-name}/test-results.md`

```python
base_path = Path(self.git_manager.config.repository_path) if self.git_manager else Path.cwd()
screenshots_dir = base_path / "screenshots" / issue_number
issue_dir = base_path / "issues" / issue_dir_name
```

## Output Structure

All project artifacts now correctly write to the repository directory:

```
/Users/shanespeering/Dev/tripflare/  (repository_path)
├── issues/
│   └── issue-{number}-{title}/
│       ├── PRD.md
│       ├── engineering-tasks.md
│       ├── code-review.md
│       ├── test-cases.md
│       └── test-results.md
├── src/
│   └── {generated code files}
├── tests/
│   └── {issue_number}/
│       └── test_suite.js
└── screenshots/
    └── {issue_number}/
        └── {screenshot files}

/Users/shanespeering/Dev/dev team 1a/  (working_directory - framework only)
├── logs/              (framework logs)
├── context_storage/   (agent context)
├── requirements/      (input requirements)
└── src/              (framework source)
```

## Fallback Behavior

If `git_manager` is not available, agents fallback to current working directory:

```python
base_path = Path(self.git_manager.config.repository_path) if self.git_manager else Path.cwd()
```

## Testing

To verify the fix works correctly:

```bash
source .venv/bin/activate
python run_sdlc.py --issue 1
```

Check that all outputs are created in `/Users/shanespeering/Dev/tripflare/` instead of the framework directory.

## Status

✅ **All agents updated**
✅ **All outputs now write to repository_path**
✅ **Framework working directory stays clean**
✅ **Ready for testing**
