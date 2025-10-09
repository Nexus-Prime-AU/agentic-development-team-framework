# API Changes - Issue #2

## New Fields Added to Project Model

### end_time
- **Type:** `string` (ISO 8601 timestamp) or `null`
- **Default:** `null`
- **Description:** Timestamp when the process terminated
- **Example:** `"2025-10-09T14:35:00Z"`

### status
- **Type:** `string`
- **Default:** `"running"`
- **Possible Values:**
  - `"running"` - Process is currently executing
  - `"killed"` - Process was manually terminated via API
  - `"completed"` - Process finished naturally or was already dead
  - `"failed"` - Process termination failed

## API Endpoint Changes

### GET /api/projects
**Response includes new fields:**
```json
{
  "projects": [
    {
      "id": "uuid",
      "name": "project-name",
      "end_time": "2025-10-09T14:35:00Z",
      "status": "killed"
    }
  ]
}
```

### GET /api/projects/:id
**Response includes new fields:**
```json
{
  "project": {
    "id": "uuid",
    "name": "project-name",
    "pid": 12345,
    "log_path": "/logs/project_20251009_143000.log",
    "created_at": "2025-10-09T14:30:00Z",
    "updated_at": "2025-10-09T14:35:00Z",
    "end_time": "2025-10-09T14:35:00Z",
    "status": "killed",
    "git_enabled": true,
    "max_turns": 200,
    "is_running": false
  }
}
```

### DELETE /api/projects/:id
**No response changes, but now updates end_time and status in database**

Response remains:
```json
{
  "message": "Project killed successfully"
}
```

But the project is now updated with:
- `end_time`: Current timestamp
- `status`: `"killed"` or `"completed"` or `"failed"`

## Frontend Integration Guide

### Calculating Duration

**Before (BUGGY):**
```javascript
// Duration kept counting after kill
const duration = Date.now() - new Date(project.created_at);
```

**After (FIXED):**
```javascript
// Duration stops when end_time is set
const endTime = project.end_time ? new Date(project.end_time) : new Date();
const duration = endTime - new Date(project.created_at);
```

### Displaying Status

**React Example:**
```javascript
function StatusBadge({ status }) {
  const colors = {
    running: 'green',
    killed: 'red',
    completed: 'blue',
    failed: 'yellow'
  };

  const labels = {
    running: 'Running',
    killed: 'Killed',
    completed: 'Completed',
    failed: 'Failed'
  };

  return (
    <span className={`badge badge-${colors[status]}`}>
      {labels[status]}
    </span>
  );
}
```

### Displaying End Time

**React Example:**
```javascript
function ProjectCard({ project }) {
  const formatDate = (isoString) => {
    return new Date(isoString).toLocaleString();
  };

  return (
    <div>
      <p>Started: {formatDate(project.created_at)}</p>
      {project.end_time && (
        <p>Ended: {formatDate(project.end_time)}</p>
      )}
      <p>Status: <StatusBadge status={project.status} /></p>
    </div>
  );
}
```

## Backward Compatibility

**Breaking Change:**
The `process_manager.kill_project()` method signature changed from returning a boolean to returning a dictionary.

**Internal Impact:**
- Only affects internal backend code
- No external API changes (REST endpoints remain the same)
- All internal callers have been updated

**External Impact:**
- ✅ REST API endpoints unchanged (same URLs, same request format)
- ✅ Additional fields in responses (backward compatible)
- ✅ Existing clients will work but won't use new fields

## Migration Checklist for Frontend

- [ ] Update duration calculation to use `end_time`
- [ ] Add status badge to project cards
- [ ] Display end_time when available
- [ ] Test that duration stops counting after kill
- [ ] Verify status transitions properly
- [ ] Update TypeScript interfaces to include new fields

## TypeScript Interface Updates

```typescript
interface Project {
  id: string;
  name: string;
  path: string;
  pid: number;
  log_path: string;
  created_at: string;
  updated_at: string;
  end_time: string | null;  // NEW
  status: 'running' | 'killed' | 'completed' | 'failed';  // NEW
  git_enabled: boolean;
  max_turns: number;
  is_running?: boolean;
}
```

## Testing the Changes

### Manual Test Steps:

1. **Create a project:**
   ```bash
   curl -X POST http://localhost:5000/api/projects \
     -H "Content-Type: application/json" \
     -d '{"path": "/path/to/project"}'
   ```

   Verify response includes:
   - `status: "running"`
   - `end_time: null`

2. **Kill the project:**
   ```bash
   curl -X DELETE http://localhost:5000/api/projects/{project_id}
   ```

3. **Get project details:**
   ```bash
   curl http://localhost:5000/api/projects/{project_id}
   ```

   Verify response includes:
   - `status: "killed"`
   - `end_time: "2025-10-09T...Z"`

4. **Check duration calculation:**
   - Calculate: `new Date(end_time) - new Date(created_at)`
   - Verify it's a fixed duration, not increasing

## Support

For questions or issues with the API changes:
- **Backend Issues:** Contact Cowboy (Lead Engineer)
- **Frontend Integration:** Coordinate with Fiona (UI/UX Developer)
- **Testing:** Work with Tony (QA Engineer)
