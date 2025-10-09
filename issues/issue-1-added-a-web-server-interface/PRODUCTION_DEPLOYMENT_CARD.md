# Production Deployment Quick Reference

**Web Server Interface - Security Approved ✅**
**Reviewer:** Colin - Security Engineer | **Date:** 2025-10-09

---

## 🚀 Pre-Deployment Checklist

### 1. Generate & Set API Key
```bash
# Generate secure API key
export SDLC_API_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"

# Save to secure location (e.g., /etc/sdlc/environment)
echo "SDLC_API_KEY=$SDLC_API_KEY" | sudo tee -a /etc/sdlc/environment
sudo chmod 600 /etc/sdlc/environment
```

### 2. Configure CORS Origins
```bash
# Production domains only (no localhost!)
export CORS_ORIGINS="https://yourdomain.com,https://app.yourdomain.com"
echo "CORS_ORIGINS=$CORS_ORIGINS" | sudo tee -a /etc/sdlc/environment
```

### 3. Update Project Path Whitelist
```bash
# Edit src/web_server/process_manager.py lines 27-31
sudo nano /opt/sdlc/src/web_server/process_manager.py

# Replace with production paths:
ALLOWED_PROJECT_BASES = [
    Path('/opt/sdlc/projects'),
    Path('/home/sdlc/projects')
]
```

### 4. Disable Debug Mode
```bash
export DEBUG=False
echo "DEBUG=False" | sudo tee -a /etc/sdlc/environment
```

### 5. Set Port (Optional)
```bash
export PORT=5000
echo "PORT=5000" | sudo tee -a /etc/sdlc/environment
```

---

## 🔒 HTTPS Configuration (Nginx)

### Install Nginx
```bash
sudo apt-get update
sudo apt-get install nginx certbot python3-certbot-nginx
```

### Configure SSL Certificate
```bash
# Let's Encrypt (Free SSL)
sudo certbot --nginx -d sdlc.yourdomain.com
```

### Nginx Configuration
```bash
sudo nano /etc/nginx/sites-available/sdlc-framework
```

**Paste this configuration:**
```nginx
upstream sdlc_app {
    server 127.0.0.1:5000;
}

server {
    listen 80;
    server_name sdlc.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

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

        proxy_pass http://sdlc_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

**Enable and restart:**
```bash
sudo ln -s /etc/nginx/sites-available/sdlc-framework /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## 🏃 Start the Server

### Option 1: Direct Python (Development/Testing)
```bash
cd /opt/sdlc
source /etc/sdlc/environment
python3 -m src.web_server.app
```

### Option 2: Gunicorn (Recommended)
```bash
# Install Gunicorn
pip install gunicorn

# Run with 4 workers
gunicorn -w 4 -b 127.0.0.1:5000 \
    --access-logfile /var/log/sdlc/access.log \
    --error-logfile /var/log/sdlc/error.log \
    src.web_server.app:app
```

### Option 3: Systemd Service (Production)
```bash
# Create service file
sudo nano /etc/systemd/system/sdlc-framework.service
```

**Paste this configuration:**
```ini
[Unit]
Description=SDLC Framework Web Server
After=network.target

[Service]
Type=simple
User=sdlc
Group=sdlc
WorkingDirectory=/opt/sdlc
Environment="PATH=/opt/sdlc/venv/bin"
EnvironmentFile=/etc/sdlc/environment
ExecStart=/opt/sdlc/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 src.web_server.app:app

# Security hardening
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ReadWritePaths=/opt/sdlc/logs /opt/sdlc/data

Restart=on-failure
RestartSec=10s

[Install]
WantedBy=multi-user.target
```

**Start service:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable sdlc-framework
sudo systemctl start sdlc-framework
sudo systemctl status sdlc-framework
```

---

## 🧪 Verification Tests

### 1. Test Health Check (No Auth Required)
```bash
curl https://sdlc.yourdomain.com/api/health

# Expected: {"status": "healthy"}
```

### 2. Test Authentication (Should Fail)
```bash
curl https://sdlc.yourdomain.com/api/projects

# Expected: {"error": "Unauthorized"} (401)
```

### 3. Test Authentication (Should Succeed)
```bash
curl -H "X-API-Key: $SDLC_API_KEY" \
     https://sdlc.yourdomain.com/api/projects

# Expected: {"projects": [...]} (200)
```

### 4. Test Command Injection Prevention
```bash
curl -X POST https://sdlc.yourdomain.com/api/projects \
     -H "X-API-Key: $SDLC_API_KEY" \
     -H "Content-Type: application/json" \
     -d '{"path": "/tmp/test; whoami"}'

# Expected: {"error": "Path contains forbidden characters"} (400)
```

### 5. Test CORS (Should Block)
```bash
curl -X OPTIONS https://sdlc.yourdomain.com/api/projects \
     -H "Origin: http://evil.com"

# Expected: Access-Control-Allow-Origin should NOT be "*"
```

### 6. Test Security Headers
```bash
curl -I https://sdlc.yourdomain.com/

# Expected headers:
# - Content-Security-Policy: default-src 'self'; ...
# - X-Frame-Options: DENY
# - X-Content-Type-Options: nosniff
# - Strict-Transport-Security: max-age=31536000; ...
```

---

## 🔐 Security Configuration Summary

| Setting | Value | Purpose |
|---------|-------|---------|
| `SDLC_API_KEY` | **REQUIRED** | API authentication |
| `CORS_ORIGINS` | Production domains | Cross-origin security |
| `DEBUG` | `False` | Disable debug mode |
| `PORT` | `5000` (default) | Server port |
| Allowed Project Bases | `/opt/sdlc/projects` | Path whitelist |

---

## 📊 Monitoring & Logging

### Log Locations
```bash
# Application logs
tail -f /var/log/sdlc/error.log

# Access logs
tail -f /var/log/sdlc/access.log

# System logs
sudo journalctl -u sdlc-framework -f
```

### Security Events to Monitor

**Failed Authentication:**
```bash
grep "Unauthorized access attempt" /var/log/sdlc/error.log
```

**Path Validation Failures:**
```bash
grep "Invalid log path requested" /var/log/sdlc/error.log
```

**Command Injection Attempts:**
```bash
grep "Path contains forbidden characters" /var/log/sdlc/error.log
```

---

## 🚨 Incident Response

### If API Key is Compromised

1. **Immediately generate new key:**
   ```bash
   export SDLC_API_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
   ```

2. **Update environment file:**
   ```bash
   sudo nano /etc/sdlc/environment
   # Update SDLC_API_KEY=<new-key>
   ```

3. **Restart service:**
   ```bash
   sudo systemctl restart sdlc-framework
   ```

4. **Review logs for unauthorized access:**
   ```bash
   grep "Unauthorized" /var/log/sdlc/error.log
   ```

5. **Update all authorized clients with new key**

---

## 📋 Post-Deployment Checklist

- [ ] HTTPS enabled with valid certificate
- [ ] `SDLC_API_KEY` set and secure
- [ ] `CORS_ORIGINS` configured for production domains only
- [ ] `DEBUG=False` set
- [ ] Project path whitelist updated
- [ ] Nginx reverse proxy configured with rate limiting
- [ ] Systemd service enabled and running
- [ ] All verification tests passing
- [ ] Log aggregation configured
- [ ] Security event monitoring enabled
- [ ] Firewall rules configured
- [ ] Server running as non-root user
- [ ] Backup and recovery procedures documented

---

## 📞 Support

**Security Issues:** Colin (Security Engineer)
**Deployment Issues:** Cowboy (Lead Developer)
**Documentation:** `/Users/shanespeering/Dev/dev team 1a/SECURITY.md`

---

**Deployment Approved By:** Colin - Security Engineer
**Date:** 2025-10-09
**Status:** ✅ Production Ready
