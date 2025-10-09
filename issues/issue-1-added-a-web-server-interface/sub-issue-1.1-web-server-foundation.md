# Sub-Issue 1.1: Web Server Foundation

**Parent Issue:** #1 - Web Server Interface
**Phase:** 1 - Foundation
**Estimated Time:** 2 Claude hours
**Assigned To:** Developer

## Description

Set up the foundational web server infrastructure using Python Flask or FastAPI. This includes the basic server skeleton, routing structure, and API endpoints for project management. The server should serve both REST API endpoints (for project CRUD operations) and static files (HTML/CSS/JS for the frontend).

## Technical requirements

**Web framework:**
- Use Flask or FastAPI (recommend Flask for simplicity)
- Serve on `http://localhost:5000` by default
- Bind to localhost only (security: not accessible from network)
- Support PORT environment variable for configuration

**API endpoints to implement:**

1. `GET /api/projects` - List all tracked projects
2. `POST /api/projects` - Create/launch new project
3. `DELETE /api/projects/{id}` - Kill a running project
4. `GET /api/projects/{id}/logs` - Get log content
5. `GET /api/projects/{id}/status` - Get current status

**Static file serving:**
- Serve HTML/CSS/JS from `/web/static/` directory
- Index route `/` serves main dashboard HTML

**Error handling:**
- Port conflict detection with helpful error message
- Graceful shutdown handling (SIGTERM/SIGINT)
- JSON error responses with proper HTTP status codes

## Directory structure to create

```
/web/
  /server/
    app.py              # Main Flask/FastAPI app
    __init__.py
  /static/
    /css/
      styles.css
    /js/
      dashboard.js
    index.html          # Main dashboard page
  /tests/
    test_api.py
```

## Success criteria

- [ ] Web server starts successfully on port 5000
- [ ] Port conflict is detected and shows clear error message
- [ ] Server binds to localhost only (verified with netstat)
- [ ] GET `/api/projects` returns empty list initially (200 OK)
- [ ] POST `/api/projects` accepts JSON payload and returns 201 Created
- [ ] DELETE `/api/projects/{id}` returns 200 OK or 404 Not Found appropriately
- [ ] GET `/api/projects/{id}/logs` returns log content or 404
- [ ] Server responds to requests in under 100ms (empty database)
- [ ] Static files (HTML/CSS/JS) are served correctly
- [ ] GET `/` serves index.html with 200 OK
- [ ] Server can be stopped gracefully with Ctrl+C
- [ ] Environment variable PORT=5001 changes server port
- [ ] All API endpoints return proper JSON error responses (4xx/5xx)
- [ ] Unit tests written for each API endpoint
- [ ] Integration test verifies server startup and shutdown

## Testing notes

Terry should create tests that:
1. Start the web server
2. Verify each API endpoint responds correctly
3. Verify static file serving works
4. Test port conflict scenario
5. Test graceful shutdown
6. Verify no zombie processes remain after tests

## Dependencies

None - this is the foundational task

## Files to create/modify

**Create:**
- `/web/server/app.py` - Main application
- `/web/static/index.html` - Dashboard HTML
- `/web/static/css/styles.css` - Basic styles
- `/web/static/js/dashboard.js` - Frontend JavaScript
- `/web/tests/test_api.py` - API tests

**Modify:**
- None

## Notes

- Keep this simple - no database yet, just API structure
- Focus on getting server running and responding to requests
- API endpoints can return mock/empty data for now
- This provides foundation for subsequent sub-issues to build on
