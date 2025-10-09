# Sub-Issue 1.3: Simple JSON Data Store

**Parent Issue:** #1 - Web Server Interface
**Phase:** 1 - Foundation
**Estimated Time:** 1 Claude hour
**Assigned To:** Developer

## Description

Create a simple, file-based data store using JSON to persist process metadata. This allows the web interface to track running projects across server restarts and provides a lightweight alternative to a full database for this use case.

## Technical requirements

**Data store features:**
- Store all process metadata in `/data/processes.json`
- Thread-safe atomic writes (write to temp file, then rename)
- File locking to prevent corruption from concurrent access
- CRUD operations: Create, Read, Update, Delete
- Load on startup, save on changes
- Validate JSON structure on load

**Data schema:**
```json
{
  "version": "1.0",
  "projects": [
    {
      "id": "uuid-string",
      "name": "my-project",
      "path": "/Users/user/projects/my-project",
      "pid": 12345,
      "pgid": 12345,
      "git_enabled": true,
      "max_turns": 200,
      "status": "running",
      "start_time": "2025-10-08T10:30:00Z",
      "end_time": null,
      "log_path": "/logs/my-project_20251008_103000.log",
      "created_at": "2025-10-08T10:30:00Z",
      "updated_at": "2025-10-08T10:35:00Z"
    }
  ]
}
```

**API interface:**
```python
class DataStore:
    def __init__(self, data_path: str)
    def create_project(self, project_data: dict) -> str  # Returns project ID
    def get_project(self, project_id: str) -> dict | None
    def get_all_projects(self) -> list[dict]
    def update_project(self, project_id: str, updates: dict) -> bool
    def delete_project(self, project_id: str) -> bool
    def save(self) -> None  # Force save to disk
    def load(self) -> None  # Reload from disk
```

**Atomic write implementation:**
```python
import json
import os
import tempfile

def atomic_write(self, data: dict):
    # Write to temp file first
    fd, tmp_path = tempfile.mkstemp(dir=self.data_dir)
    try:
        with os.fdopen(fd, 'w') as f:
            json.dump(data, f, indent=2)
        # Atomic rename
        os.replace(tmp_path, self.data_path)
    except Exception:
        os.unlink(tmp_path)
        raise
```

**File locking:**
- Use `fcntl.flock()` on Unix systems
- Acquire lock before read/write operations
- Release lock immediately after
- Handle lock timeout gracefully

## Directory structure

```
/data/
  processes.json        # Main data store
  processes.json.bak    # Backup on each save
/web/server/
  data_store.py         # Data store implementation
/web/tests/
  test_data_store.py
```

## Success criteria

- [ ] Data store creates `/data/` directory if missing
- [ ] Creates empty processes.json on first run
- [ ] Can create new project entry and returns UUID
- [ ] Can retrieve project by ID
- [ ] Can retrieve all projects as list
- [ ] Can update project fields (e.g., status, end_time)
- [ ] Can delete project by ID
- [ ] File writes are atomic (no corruption if interrupted)
- [ ] File locking prevents concurrent write corruption
- [ ] Backup file created before each save
- [ ] Invalid JSON is detected and reported on load
- [ ] Empty/missing file is handled gracefully
- [ ] All timestamps stored in ISO 8601 format
- [ ] Data persists across process restarts
- [ ] Concurrent reads work correctly (multiple threads)
- [ ] Concurrent writes are serialized (no data loss)
- [ ] Get operation returns None for non-existent ID
- [ ] Update operation returns False for non-existent ID
- [ ] Delete operation returns False for non-existent ID

## Testing notes

Terry should create tests that:
1. Create data store with empty file
2. Add multiple projects
3. Retrieve projects individually and as list
4. Update project status and verify
5. Delete project and verify removal
6. Test atomic write by simulating interruption
7. Test file locking with concurrent writes
8. Test loading invalid JSON (should fail gracefully)
9. Test backup file creation
10. Test data persistence across instances

## Dependencies

- Sub-issue 1.1 (Web Server Foundation)
- Used by Sub-issue 1.2 (Process Manager)

## Files to create/modify

**Create:**
- `/web/server/data_store.py` - Data store implementation
- `/data/processes.json` - Initial empty data file
- `/web/tests/test_data_store.py` - Data store tests

**Modify:**
- `/web/server/process_manager.py` - Use data store for persistence
- `/web/server/app.py` - Initialize data store on startup

## Notes

- Keep it simple - this is not a full database
- Focus on reliability and atomicity
- File locking is critical for multi-threaded web server
- Consider using `filelock` library for cross-platform locking
- Backup file provides recovery option if main file corrupts
- JSON is human-readable for easy debugging
- Future: Could migrate to SQLite if needs grow
