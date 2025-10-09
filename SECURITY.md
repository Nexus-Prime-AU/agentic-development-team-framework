# Security Configuration Guide

This document provides security configuration instructions for the SDLC Framework Web Server.

## Overview

The web server has been hardened with the following security controls:

1. **Command Injection Prevention** - Path validation with whitelist
2. **Path Traversal Prevention** - Log path validation
3. **API Key Authentication** - Required for all API endpoints
4. **CORS Configuration** - Restricted origins
5. **Input Validation** - Type checking and bounds validation
6. **Security Headers** - CSP, X-Frame-Options, etc.
7. **File Size Limits** - DoS prevention
8. **Error Message Sanitization** - No internal details exposed

## Quick Start

### 1. Generate API Key

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 2. Set Environment Variables

```bash
export SDLC_API_KEY="your-generated-api-key-here"
export CORS_ORIGINS="http://localhost:5000,https://yourdomain.com"
```

### 3. Start the Server

```bash
python3 -m src.web_server.app
```

## Authentication

### API Key Authentication

All API endpoints (except `/api/health`) require API key authentication.

**Setting API Key:**

```bash
export SDLC_API_KEY="your-secret-api-key"
```

**Making Authenticated Requests:**

```bash
curl -H "X-API-Key: your-secret-api-key" http://localhost:5000/api/projects
```

**Python Example:**

```python
import requests

headers = {'X-API-Key': 'your-secret-api-key'}
response = requests.get('http://localhost:5000/api/projects', headers=headers)
```

**JavaScript Example:**

```javascript
fetch('http://localhost:5000/api/projects', {
    headers: {
        'X-API-Key': 'your-secret-api-key'
    }
})
```

## CORS Configuration

By default, CORS is configured for `http://localhost:5000`. To allow additional origins:

```bash
export CORS_ORIGINS="http://localhost:5000,https://app.yourdomain.com,https://yourdomain.com"
```

**Production Configuration:**

```bash
# Only allow production domain
export CORS_ORIGINS="https://yourdomain.com"
```

## Project Path Whitelist

Only projects within allowed base directories can be started. Configure in `src/web_server/process_manager.py`:

```python
ALLOWED_PROJECT_BASES = [
    Path('/Users/shanespeering/Dev'),
    Path('/opt/sdlc/projects'),
    Path('/home/sdlc/projects')
]
```

## Security Headers

The following security headers are automatically added to all responses:

| Header | Value | Purpose |
|--------|-------|---------|
| Content-Security-Policy | `default-src 'self'; ...` | Prevent XSS attacks |
| X-Content-Type-Options | `nosniff` | Prevent MIME sniffing |
| X-Frame-Options | `DENY` | Prevent clickjacking |
| X-XSS-Protection | `1; mode=block` | Browser XSS protection |
| Referrer-Policy | `strict-origin-when-cross-origin` | Control referrer info |
| Permissions-Policy | `geolocation=(), ...` | Disable unnecessary features |
| Strict-Transport-Security | `max-age=31536000; ...` | Enforce HTTPS (when enabled) |

## File Size Limits

### Log Files

- **Max Size for Full Read:** 10MB
- **Large File Behavior:** Returns last 1000 lines only
- **Prevents:** Memory exhaustion DoS attacks

## Input Validation

### Project Path

- Must be absolute path
- Must exist and be a directory
- Must be within allowed base directories
- Cannot contain shell metacharacters: `;`, `|`, `&`, `` ` ``, `$`, `(`, `)`

### Max Turns

- Must be integer
- Range: 1-1000
- Default: 200

### Project ID

- Must be valid UUID format
- Pattern: `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`

## Error Handling

All errors are sanitized to prevent information disclosure:

**Internal Errors:**
- Generic message returned to client
- Full details logged server-side only
- No stack traces exposed

**Validation Errors:**
- Specific validation message returned
- No internal paths or system info

## Deployment Security Checklist

### Required

- [ ] Set `SDLC_API_KEY` environment variable
- [ ] Configure `CORS_ORIGINS` for production domains
- [ ] Review and update `ALLOWED_PROJECT_BASES`
- [ ] Set `DEBUG=False` in production
- [ ] Use HTTPS with valid SSL/TLS certificate
- [ ] Run server as non-root user
- [ ] Configure firewall to restrict access

### Recommended

- [ ] Implement rate limiting (e.g., via nginx)
- [ ] Set up log aggregation and monitoring
- [ ] Enable security event alerts
- [ ] Regular security audits
- [ ] Rotate API keys periodically
- [ ] Use secrets management (e.g., HashiCorp Vault)

### Optional

- [ ] Add IP whitelisting
- [ ] Implement request signing
- [ ] Add DDoS protection (e.g., Cloudflare)
- [ ] Set up intrusion detection

## Production Deployment

### Option 1: Direct Python

```bash
# Set environment variables
export SDLC_API_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
export CORS_ORIGINS="https://yourdomain.com"
export DEBUG=False

# Run server
python3 -m src.web_server.app
```

### Option 2: Gunicorn (Recommended)

```bash
pip install gunicorn

gunicorn -w 4 -b 0.0.0.0:5000 \
    --access-logfile /var/log/sdlc/access.log \
    --error-logfile /var/log/sdlc/error.log \
    src.web_server.app:app
```

### Option 3: Nginx Reverse Proxy (Best)

**Nginx Configuration:**

```nginx
server {
    listen 443 ssl http2;
    server_name sdlc.yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/sdlc.yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/sdlc.yourdomain.com/privkey.pem;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "DENY" always;
    add_header X-Content-Type-Options "nosniff" always;

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;

    location / {
        limit_req zone=api_limit burst=20 nodelay;

        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Security Incident Response

### If API Key is Compromised

1. **Immediately** generate new API key:
   ```bash
   export SDLC_API_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
   ```

2. Restart the server to load new key

3. Update all clients with new key

4. Review logs for unauthorized access:
   ```bash
   grep "Unauthorized" /var/log/sdlc/error.log
   ```

### If Security Vulnerability Discovered

1. Document the vulnerability
2. Assess impact and severity
3. Apply hotfix if available
4. Review security audit logs
5. Conduct post-incident review

## Security Testing

### Run Security Tests

```bash
pytest tests/test_security.py -v
```

### Manual Security Testing

**Test Command Injection:**

```bash
curl -X POST http://localhost:5000/api/projects \
  -H "X-API-Key: your-key" \
  -H "Content-Type: application/json" \
  -d '{"path": "/tmp/test; whoami"}'

# Expected: 400 Bad Request with error message
```

**Test Path Traversal:**

```bash
# Attempt to read /etc/passwd via traversal
# Should be blocked by path validation
```

**Test Authentication:**

```bash
curl http://localhost:5000/api/projects

# Expected: 401 Unauthorized
```

## Monitoring and Logging

### Security Events to Monitor

1. **Failed authentication attempts**
   - Pattern: `Unauthorized access attempt`
   - Action: Alert if > 10 attempts/minute

2. **Path validation failures**
   - Pattern: `Invalid log path requested`
   - Action: Log and review

3. **Command injection attempts**
   - Pattern: `Path contains forbidden characters`
   - Action: Alert immediately

4. **Large file access**
   - Pattern: `Log file too large`
   - Action: Monitor for DoS attempts

### Log Locations

- **Application Logs:** `/var/log/sdlc/app.log`
- **Access Logs:** `/var/log/sdlc/access.log`
- **Error Logs:** `/var/log/sdlc/error.log`
- **Security Events:** Logged with `WARNING` or `ERROR` level

## Security Best Practices

1. **API Keys**
   - Generate with sufficient entropy (32+ characters)
   - Store in environment variables, never in code
   - Rotate periodically (e.g., every 90 days)
   - Use secrets management in production

2. **Network Security**
   - Use HTTPS in production
   - Restrict CORS to specific domains
   - Implement rate limiting
   - Use firewall rules

3. **Access Control**
   - Run server as non-root user
   - Restrict file permissions
   - Limit project path whitelist
   - Review access logs regularly

4. **Monitoring**
   - Enable audit logging
   - Set up security alerts
   - Monitor for anomalies
   - Regular security reviews

## Compliance

### Data Protection

- All log files are stored locally
- No PII is collected or stored
- Path validation prevents unauthorized file access
- Logs can be encrypted at rest (configure separately)

### Audit Trail

- All API requests are logged
- Authentication failures are logged
- Security events are logged with context
- Logs include timestamp, IP, and action

## Support

For security-related questions or to report vulnerabilities:

- **Email:** security@yourdomain.com
- **Slack:** #sdlc-security
- **Documentation:** `/Users/shanespeering/Dev/dev team 1a/issues/issue-1-added-a-web-server-interface/security.md`

## References

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Flask Security Best Practices](https://flask.palletsprojects.com/en/latest/security/)
- [Python Security Guidelines](https://python.readthedocs.io/en/stable/library/security_warnings.html)
