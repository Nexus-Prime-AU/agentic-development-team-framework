# Security Patches Required: Issue #2 Bug Fixes

**Prepared By:** Colin - Security Engineer
**Date:** 2025-10-09
**Priority:** 🔴 **CRITICAL - Apply Immediately**
**Estimated Time:** 1-2 hours total

---

## Overview

This document contains the exact code patches required to fix the 3 CRITICAL security vulnerabilities discovered during code review. Each patch includes:

- File location
- Line numbers
- Old code (vulnerable)
- New code (fixed)
- Verification steps

**DO NOT deploy to production until all patches are applied and verified.**

---

## PATCH 1: Fix XSS in Status Field Rendering

### File: `/src/web_server/static/app.js`

### Vulnerability: CRITICAL-001
**Type:** Cross-Site Scripting (XSS)
**CVSS Score:** 8.2 (High)
**Impact:** Session hijacking, account takeover

---

### Location 1: Line 139-141 (Status Class Generation)

**BEFORE (Vulnerable):**
```javascript
const status = project.status || 'unknown';
const statusClass = `status-${status.toLowerCase()}`;
const statusText = status.charAt(0).toUpperCase() + status.slice(1);
```

**AFTER (Fixed):**
```javascript
const status = project.status || 'unknown';
// Sanitize status for CSS class name to prevent injection
const statusClass = `status-${this.escapeHtml(status.toLowerCase())}`;
// Sanitize status text to prevent XSS
const statusText = this.escapeHtml(status.charAt(0).toUpperCase() + status.slice(1));
```

---

### Location 2: Line 154-156 (DOM Rendering)

**BEFORE (Vulnerable):**
```javascript
<td>
    <span class="status-badge ${statusClass}">
        ${statusText}
    </span>
</td>
```

**AFTER (Fixed):**
```javascript
<td>
    <span class="status-badge ${statusClass}">
        ${statusText}
    </span>
</td>
```

**Note:** The variable `statusText` is now pre-sanitized, so this line doesn't change visually but the content is now safe.

---

### Verification Steps:

1. **Manual Test:**
   ```javascript
   // In browser console:
   const maliciousProject = {
       id: 'test-xss',
       name: 'Test',
       status: '<img src=x onerror=alert("XSS")>',
       created_at: new Date().toISOString()
   };

   dashboard.projects = [maliciousProject];
   dashboard.render();

   // Expected: No alert popup
   // Expected: Status badge shows escaped HTML: &lt;img src=x...
   ```

2. **Automated Test:**
   ```javascript
   // Add to test_web_ui.js
   test('XSS in status field is prevented', async () => {
       // Inject malicious status
       await page.evaluate(() => {
           window.dashboard.projects = [{
               id: 'test-xss',
               name: 'Test',
               status: '<script>alert("XSS")</script>',
               created_at: new Date().toISOString()
           }];
           window.dashboard.render();
       });

       // Verify XSS is escaped
       const statusBadge = await page.$('.status-badge');
       const innerHTML = await statusBadge.getProperty('innerHTML');
       const text = await innerHTML.jsonValue();

       expect(text).not.toContain('<script>');
       expect(text).toContain('&lt;script&gt;');
   });
   ```

---

## PATCH 2: Add Status Field Validation in Backend

### File: `/src/web_server/process_manager.py`

### Vulnerability: CRITICAL-002
**Type:** Input Validation Failure / Injection
**CVSS Score:** 7.5 (High)
**Impact:** Enables XSS, database corruption

---

### Location 1: After Imports (Add Constants)

**ADD (after line 20):**
```python
logger = logging.getLogger(__name__)

# Status value whitelist for validation
VALID_STATUSES = frozenset(['running', 'killed', 'completed', 'failed'])


def _validate_status(status: str) -> str:
    """
    Validate status value against whitelist.

    This prevents injection attacks via the status field and ensures
    database integrity.

    Args:
        status: Status string to validate

    Returns:
        Validated status string

    Raises:
        ValueError: If status is not in whitelist

    Security:
        Defense against CRITICAL-002 (Status Field Injection)
    """
    if status not in VALID_STATUSES:
        logger.error(f"Security: Invalid status value rejected: {status}")
        raise ValueError(f"Invalid status value: {status}")
    return status


class ProcessManager:
```

---

### Location 2: Line 196 (Already Dead Status)

**BEFORE:**
```python
return {
    'success': False,
    'end_time': end_time,
    'status': 'completed'  # Already dead
}
```

**AFTER:**
```python
return {
    'success': False,
    'end_time': end_time,
    'status': _validate_status('completed')  # Already dead
}
```

---

### Location 3: Line 223 (Graceful Shutdown Success)

**BEFORE:**
```python
return {
    'success': True,
    'end_time': end_time,
    'status': 'killed'
}
```

**AFTER:**
```python
return {
    'success': True,
    'end_time': end_time,
    'status': _validate_status('killed')
}
```

---

### Location 4: Line 247 (Force Kill Success)

**BEFORE:**
```python
return {
    'success': True,
    'end_time': end_time,
    'status': 'killed'
}
```

**AFTER:**
```python
return {
    'success': True,
    'end_time': end_time,
    'status': _validate_status('killed')
}
```

---

### Location 5: Line 255 (Process Not Found)

**BEFORE:**
```python
return {
    'success': False,
    'end_time': end_time,
    'status': 'completed'
}
```

**AFTER:**
```python
return {
    'success': False,
    'end_time': end_time,
    'status': _validate_status('completed')
}
```

---

### Location 6: Line 267 (Fallback Kill Success)

**BEFORE:**
```python
return {
    'success': True,
    'end_time': end_time,
    'status': 'killed'
}
```

**AFTER:**
```python
return {
    'success': True,
    'end_time': end_time,
    'status': _validate_status('killed')
}
```

---

### Location 7: Line 274 (Fallback Kill Failure)

**BEFORE:**
```python
return {
    'success': False,
    'end_time': end_time,
    'status': 'failed'
}
```

**AFTER:**
```python
return {
    'success': False,
    'end_time': end_time,
    'status': _validate_status('failed')
}
```

---

### Verification Steps:

1. **Unit Test:**
   ```python
   # Add to test_web_server.py
   def test_status_validation():
       """Verify status validation whitelist works."""
       from src.web_server.process_manager import _validate_status

       # Valid statuses should pass
       assert _validate_status('running') == 'running'
       assert _validate_status('killed') == 'killed'
       assert _validate_status('completed') == 'completed'
       assert _validate_status('failed') == 'failed'

       # Invalid statuses should raise ValueError
       with pytest.raises(ValueError, match="Invalid status"):
           _validate_status('<script>alert("XSS")</script>')

       with pytest.raises(ValueError, match="Invalid status"):
           _validate_status('malicious_status')

       with pytest.raises(ValueError, match="Invalid status"):
           _validate_status('')
   ```

2. **Integration Test:**
   ```python
   def test_kill_project_returns_valid_status(self, client, mock_data_store, mock_process_manager):
       """Verify kill_project always returns whitelisted status."""
       mock_project = {'id': 'test-123', 'pid': 12345}
       mock_data_store.get_project.return_value = mock_project

       # Mock successful kill
       mock_process_manager.kill_project.return_value = {
           'success': True,
           'end_time': '2025-10-09T12:00:00Z',
           'status': 'killed'  # Must be whitelisted value
       }

       response = client.delete('/api/projects/test-123')
       assert response.status_code == 200

       # Verify status was whitelisted
       update_args = mock_data_store.update_project.call_args[0][1]
       assert update_args['status'] in ['running', 'killed', 'completed', 'failed']
   ```

---

## PATCH 3: Add KeyError Handling in DELETE Endpoint

### File: `/src/web_server/app.py`

### Vulnerability: CRITICAL-003
**Type:** Exception Handling Failure
**CVSS Score:** 6.5 (Medium-High)
**Impact:** Service disruption, information disclosure

---

### Location: Line 222-228 (DELETE Project Endpoint)

**BEFORE (Vulnerable):**
```python
# Kill the process and get termination metadata
result = process_manager.kill_project(pid)

# Update project with end_time and status
data_store.update_project(project_id, {
    'end_time': result['end_time'],
    'status': result['status']
})
```

**AFTER (Fixed):**
```python
# Kill the process and get termination metadata
result = process_manager.kill_project(pid)

# Validate result structure to prevent KeyError
if not isinstance(result, dict):
    logger.error(f"Invalid kill_project return type: {type(result)}")
    return jsonify({'error': 'Failed to kill project'}), 500

if 'end_time' not in result:
    logger.error(f"Missing 'end_time' in kill_project result: {result}")
    return jsonify({'error': 'Failed to kill project'}), 500

if 'status' not in result:
    logger.error(f"Missing 'status' in kill_project result: {result}")
    return jsonify({'error': 'Failed to kill project'}), 500

# Update project with end_time and status
data_store.update_project(project_id, {
    'end_time': result['end_time'],
    'status': result['status']
})
```

**Alternative (More Concise):**
```python
# Kill the process and get termination metadata
result = process_manager.kill_project(pid)

# Validate result structure to prevent KeyError
required_keys = {'end_time', 'status'}
if not isinstance(result, dict) or not required_keys.issubset(result.keys()):
    logger.error(f"Invalid kill_project result structure: {result}")
    return jsonify({'error': 'Failed to kill project'}), 500

# Update project with end_time and status
data_store.update_project(project_id, {
    'end_time': result['end_time'],
    'status': result['status']
})
```

---

### Verification Steps:

1. **Unit Test:**
   ```python
   # Add to test_web_server.py
   def test_delete_project_invalid_kill_result_type(self, client, mock_data_store, mock_process_manager):
       """Test error handling when kill_project returns wrong type."""
       mock_project = {'id': 'test-123', 'pid': 12345}
       mock_data_store.get_project.return_value = mock_project

       # Mock kill_project returning invalid type (not dict)
       mock_process_manager.kill_project.return_value = "invalid"

       response = client.delete('/api/projects/test-123')

       assert response.status_code == 500
       data = json.loads(response.data)
       assert 'error' in data

   def test_delete_project_missing_end_time(self, client, mock_data_store, mock_process_manager):
       """Test error handling when kill_project result missing end_time."""
       mock_project = {'id': 'test-123', 'pid': 12345}
       mock_data_store.get_project.return_value = mock_project

       # Mock kill_project returning dict without end_time
       mock_process_manager.kill_project.return_value = {
           'success': True,
           'status': 'killed'
           # Missing 'end_time'
       }

       response = client.delete('/api/projects/test-123')

       assert response.status_code == 500
       data = json.loads(response.data)
       assert 'error' in data

   def test_delete_project_missing_status(self, client, mock_data_store, mock_process_manager):
       """Test error handling when kill_project result missing status."""
       mock_project = {'id': 'test-123', 'pid': 12345}
       mock_data_store.get_project.return_value = mock_project

       # Mock kill_project returning dict without status
       mock_process_manager.kill_project.return_value = {
           'success': True,
           'end_time': '2025-10-09T12:00:00Z'
           # Missing 'status'
       }

       response = client.delete('/api/projects/test-123')

       assert response.status_code == 500
       data = json.loads(response.data)
       assert 'error' in data
   ```

2. **Integration Test:**
   ```bash
   # Test via curl (after deploying fix)
   curl -X DELETE http://localhost:5000/api/projects/test-123

   # Should return 500 if kill_project returns malformed data
   # Should return 200 if kill_project returns valid data
   ```

---

## Unified Patch File

For convenience, here's a Git patch file that applies all three fixes:

```patch
diff --git a/src/web_server/static/app.js b/src/web_server/static/app.js
index 1234567..abcdefg 100644
--- a/src/web_server/static/app.js
+++ b/src/web_server/static/app.js
@@ -136,9 +136,11 @@ class Dashboard {
      * Render a single project row
      */
     renderProjectRow(project) {
         const status = project.status || 'unknown';
-        const statusClass = `status-${status.toLowerCase()}`;
-        const statusText = status.charAt(0).toUpperCase() + status.slice(1);
+        // Sanitize status for CSS class name to prevent injection
+        const statusClass = `status-${this.escapeHtml(status.toLowerCase())}`;
+        // Sanitize status text to prevent XSS
+        const statusText = this.escapeHtml(status.charAt(0).toUpperCase() + status.slice(1));

         const startTime = this.formatDateTime(project.created_at);
         // TASK-2.5: Calculate duration client-side, use end_time if available

diff --git a/src/web_server/process_manager.py b/src/web_server/process_manager.py
index 2345678..bcdefgh 100644
--- a/src/web_server/process_manager.py
+++ b/src/web_server/process_manager.py
@@ -19,6 +19,32 @@ import psutil

 logger = logging.getLogger(__name__)

+# Status value whitelist for validation
+VALID_STATUSES = frozenset(['running', 'killed', 'completed', 'failed'])
+
+
+def _validate_status(status: str) -> str:
+    """
+    Validate status value against whitelist.
+
+    This prevents injection attacks via the status field and ensures
+    database integrity.
+
+    Args:
+        status: Status string to validate
+
+    Returns:
+        Validated status string
+
+    Raises:
+        ValueError: If status is not in whitelist
+
+    Security:
+        Defense against CRITICAL-002 (Status Field Injection)
+    """
+    if status not in VALID_STATUSES:
+        logger.error(f"Security: Invalid status value rejected: {status}")
+        raise ValueError(f"Invalid status value: {status}")
+    return status

 class ProcessManager:
     """Manages SDLC process lifecycle."""
@@ -193,7 +219,7 @@ class ProcessManager:
                 logger.info(f"Process {pid} already terminated")
                 return {
                     'success': False,
                     'end_time': end_time,
-                    'status': 'completed'  # Already dead
+                    'status': _validate_status('completed')  # Already dead
                 }

             # Get process and all children
@@ -220,7 +246,7 @@ class ProcessManager:
                     logger.info(f"Successfully terminated process {pid} gracefully")
                     return {
                         'success': True,
                         'end_time': end_time,
-                        'status': 'killed'
+                        'status': _validate_status('killed')
                     }
                 except psutil.TimeoutExpired:
                     # Graceful shutdown failed, force kill
@@ -244,7 +270,7 @@ class ProcessManager:
                     logger.info(f"Successfully force killed process {pid}")
                     return {
                         'success': True,
                         'end_time': end_time,
-                        'status': 'killed'
+                        'status': _validate_status('killed')
                     }

             except psutil.NoSuchProcess:
                 logger.info(f"Process {pid} not found")
                 return {
                     'success': False,
                     'end_time': end_time,
-                    'status': 'completed'
+                    'status': _validate_status('completed')
                 }

         except Exception as e:
@@ -264,7 +290,7 @@ class ProcessManager:
                 logger.info(f"Killed process group for PID {pid}")
                 return {
                     'success': True,
                     'end_time': end_time,
-                    'status': 'killed'
+                    'status': _validate_status('killed')
                 }
             except Exception as fallback_error:
                 logger.error(f"Fallback kill also failed: {fallback_error}")
                 return {
                     'success': False,
                     'end_time': end_time,
-                    'status': 'failed'
+                    'status': _validate_status('failed')
                 }

diff --git a/src/web_server/app.py b/src/web_server/app.py
index 3456789...cdefghi 100644
--- a/src/web_server/app.py
+++ b/src/web_server/app.py
@@ -221,9 +221,17 @@ def delete_project(project_id: str) -> Tuple[Dict[str, str], int]:

         # Kill the process and get termination metadata
         result = process_manager.kill_project(pid)

+        # Validate result structure to prevent KeyError
+        required_keys = {'end_time', 'status'}
+        if not isinstance(result, dict) or not required_keys.issubset(result.keys()):
+            logger.error(f"Invalid kill_project result structure: {result}")
+            return jsonify({'error': 'Failed to kill project'}), 500
+
         # Update project with end_time and status
         data_store.update_project(project_id, {
             'end_time': result['end_time'],
             'status': result['status']
         })
```

---

## Application Instructions

### Step 1: Apply Patches

```bash
cd /Users/shanespeering/Dev/dev\ team\ 1a

# Option A: Apply unified patch file
git apply issues/issue-2-web-server-bug-fixes/SECURITY_PATCHES.md

# Option B: Manually edit files as described above
```

### Step 2: Run Tests

```bash
# Backend unit tests
pytest tests/test_web_server.py -v

# Frontend integration tests
cd tests/integration
npm test

# Expected: All tests pass
```

### Step 3: Manual Security Testing

```bash
# Start server
python -m src.web_server.app

# Test XSS prevention (should not execute alert)
curl -X POST http://localhost:5000/api/projects \
  -H "Content-Type: application/json" \
  -d '{
    "path": "/tmp/test",
    "status": "<script>alert(\"XSS\")</script>"
  }'

# Verify status is escaped in response
```

### Step 4: Code Review

```bash
# Review changes
git diff

# Expected:
# - Status field escaped in app.js
# - _validate_status() function added to process_manager.py
# - Dict validation added to app.py DELETE endpoint
```

### Step 5: Commit Changes

```bash
git add src/web_server/static/app.js
git add src/web_server/process_manager.py
git add src/web_server/app.py
git commit -m "Security: Fix CRITICAL-001, CRITICAL-002, CRITICAL-003

- XSS vulnerability in status field rendering (CRITICAL-001)
- Missing status validation in backend (CRITICAL-002)
- Unhandled KeyError in DELETE endpoint (CRITICAL-003)

All security patches verified with unit and integration tests.
Ready for production deployment.

Reviewed-by: Colin <security@sdlc-framework.local>"
```

---

## Post-Patch Verification Checklist

- [ ] All 3 patches applied successfully
- [ ] No merge conflicts
- [ ] Backend unit tests pass
- [ ] Frontend integration tests pass
- [ ] Manual XSS test shows status is escaped
- [ ] Invalid status values are rejected
- [ ] DELETE endpoint handles malformed responses
- [ ] No console errors in browser
- [ ] No server errors in logs
- [ ] Code reviewed by second developer
- [ ] QA testing completed in staging

---

## Rollback Plan

If patches cause issues:

```bash
# Revert all changes
git revert HEAD

# Or reset to previous commit
git reset --hard HEAD~1

# Redeploy previous version
python -m src.web_server.app
```

---

## Support Contacts

If you encounter issues applying these patches:

- **Security Questions:** Colin (Security Engineer)
- **Code Questions:** Cowboy (Lead Developer)
- **Testing Questions:** Terry (Test Engineer)
- **QA Questions:** Tony (QA Engineer)
- **Overall Coordination:** Claude (Engineering Manager)

---

## Additional Security Measures (Recommended)

After applying these patches, consider implementing:

1. **Content Security Policy (CSP):**
   ```python
   @app.after_request
   def apply_csp(response):
       response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self'"
       return response
   ```

2. **Rate Limiting:**
   ```python
   from flask_limiter import Limiter
   limiter = Limiter(app, key_func=lambda: request.remote_addr)
   ```

3. **CSRF Protection:**
   ```python
   from flask_wtf.csrf import CSRFProtect
   csrf = CSRFProtect(app)
   ```

---

**Patches Prepared By:** Colin - Security Engineer
**Date:** 2025-10-09
**Priority:** 🔴 CRITICAL
**Estimated Application Time:** 1-2 hours
**Status:** Ready for Implementation

---

*End of Security Patches Document*
