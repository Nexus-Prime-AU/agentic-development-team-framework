# Autonomous SDLC Framework - Troubleshooting Guide

**Version:** 1.0.0
**Last Updated:** 2025-10-05

## Table of Contents

1. [Quick Diagnostics](#quick-diagnostics)
2. [Common Issues](#common-issues)
3. [Configuration Problems](#configuration-problems)
4. [Agent Issues](#agent-issues)
5. [Git Integration Problems](#git-integration-problems)
6. [API and Rate Limiting](#api-and-rate-limiting)
7. [Context Management Issues](#context-management-issues)
8. [Build and Test Failures](#build-and-test-failures)
9. [Performance Problems](#performance-problems)
10. [Log Analysis](#log-analysis)
11. [Recovery Procedures](#recovery-procedures)
12. [Getting Help](#getting-help)

---

## Quick Diagnostics

### Step 1: Check Framework Health

```bash
# Verify installation
python verify_agents.py

# Expected output:
# ✓ Configuration loaded successfully
# ✓ All agents loaded and mapped
# ✓ Directory structure verified
# ✓ Framework ready
```

### Step 2: Check Configuration

```bash
# Validate config syntax
python -c "from src.config.config_loader import ConfigLoader; ConfigLoader.load_config('config/config.yaml')"

# Should return without errors
```

### Step 3: Check API Access

```bash
# Test Anthropic API key
echo $ANTHROPIC_API_KEY

# Should print your API key (sk-ant-...)
```

### Step 4: Review Recent Logs

```bash
# Check process log
tail -50 logs/{ISSUE_NUMBER}/process.log

# Check error log
tail -50 logs/{ISSUE_NUMBER}/errors.log
```

---

## Common Issues

### Issue: Process Hangs at Startup

**Symptoms**:
- Framework starts but nothing happens
- No log entries created
- Process doesn't respond to Ctrl+C

**Causes**:
1. Missing or invalid API key
2. Network connectivity issues
3. File permission problems

**Solutions**:

```bash
# 1. Verify API key is set
echo $ANTHROPIC_API_KEY

# If empty, set it:
export ANTHROPIC_API_KEY="sk-ant-your-key-here"

# 2. Test network connectivity
curl https://api.anthropic.com/v1/health

# 3. Check file permissions
ls -la requirements/
ls -la logs/

# Fix permissions if needed:
chmod -R u+rw requirements/ logs/ issues/
```

### Issue: "Requirements file not found"

**Symptoms**:
- Error message: `Requirements file not found for issue XXX`

**Causes**:
- Incorrect file naming
- File in wrong directory
- Missing .txt extension

**Solutions**:

```bash
# Check file exists and is named correctly
ls -la requirements/

# Correct naming:
# ✓ requirements/123.txt
# ✓ requirements/issue-123.txt
# ✗ requirements/123.md
# ✗ requirements/req-123.txt

# Move file to correct location:
mv wrong-location/123.txt requirements/123.txt
```

### Issue: "PRD generation failed"

**Symptoms**:
- Process fails during PRD phase
- Error in logs: "PRD generation failed"

**Causes**:
1. Insufficient requirements detail
2. API rate limit hit
3. Invalid success criteria format

**Solutions**:

**1. Check requirements file quality:**
```bash
# Requirements should have these sections:
# - Title
# - Description
# - Requirements
# - Success Criteria

# Example check:
grep -E "##\s*(Description|Requirements|Success Criteria)" requirements/123.txt
```

**2. Check API rate limits:**
```bash
# Review logs for rate limit errors
grep "rate limit" logs/123/errors.log

# If rate limited, wait 60 seconds and retry
sleep 60
python run_sdlc.py --recover 123
```

**3. Validate success criteria format:**
```markdown
## Success Criteria
- Specific, measurable criterion 1
- Testable criterion 2
- Observable criterion 3

# NOT:
## Success Criteria
- It works
- Everything is good
```

### Issue: Build Failures

**Symptoms**:
- Process fails during implementation phase
- Error: "Build failed with exit code 1"

**Causes**:
1. TypeScript compilation errors
2. Missing dependencies
3. Syntax errors in generated code

**Solutions**:

**1. Check build output:**
```bash
# Review build log
cat logs/123/Developer.log | grep -A 20 "Build failed"

# Common issues:
# - Missing imports
# - Type errors
# - Syntax errors
```

**2. Run build manually:**
```bash
# Switch to feature branch
git checkout feature/123-your-feature

# Run build
npm run build

# Fix any errors and commit:
git add .
git commit -m "[123] Fix build errors"
git push

# Resume process
python run_sdlc.py --recover 123
```

**3. Check dependencies:**
```bash
# Ensure all dependencies installed
npm install

# Clear cache if needed
rm -rf node_modules
npm install
```

### Issue: Test Failures

**Symptoms**:
- Tests fail during execution
- Process stuck in test_execution phase

**Causes**:
1. Test environment not ready
2. Missing test credentials
3. Puppeteer browser issues

**Solutions**:

**1. Check test environment:**
```bash
# Ensure test database is running
# Ensure required services are up

# Check test credentials
grep "test@" .env
# Should have test user credentials
```

**2. Puppeteer issues:**
```bash
# Install Chromium dependencies (Linux)
sudo apt-get install -y libgbm-dev libasound2

# macOS - install Chrome
brew install --cask google-chrome

# Verify Puppeteer can launch
node -e "const puppeteer = require('puppeteer'); (async () => { const browser = await puppeteer.launch(); await browser.close(); })()"
```

**3. Run tests manually:**
```bash
# Execute test file directly
npm test tests/123/

# Review test output
# Fix any issues
# Commit fixes
```

### Issue: Git Conflicts

**Symptoms**:
- Process paused with "merge conflicts detected"
- Cannot auto-resolve conflicts

**Causes**:
- Complex overlapping changes
- Concurrent modifications to same files

**Solutions**:

```bash
# 1. Review conflict details
cat issues/issue-123-title/merge-conflicts.md

# 2. Switch to feature branch
git checkout feature/123-your-feature

# 3. Manually resolve conflicts
git status  # See conflicted files
# Edit files to resolve conflicts

# 4. Mark as resolved
git add resolved-file.ts
git commit -m "[123] Resolve merge conflicts"
git push

# 5. Resume process
python run_sdlc.py --recover 123
```

### Issue: Context Overflow

**Symptoms**:
- Error: "Context size exceeded limit"
- Process becomes very slow

**Causes**:
- Too much historical data
- Large file contents in context
- Many iterations without summarization

**Solutions**:

**1. Trigger manual summarization:**
```python
from src.context.context_manager import ContextManager

manager = ContextManager(storage_dir="context_storage")

# Summarize agent context
await manager.summarize_context("Developer", "123")
```

**2. Adjust threshold:**
```yaml
# config/config.yaml
agents:
  context_token_limit: 100000
  context_summarization_threshold: 0.7  # Lower = summarize sooner
```

**3. Clear old context (only if stuck):**
```bash
# Backup first!
cp -r context_storage/123 context_storage/123.backup

# Remove non-critical context
rm context_storage/123/developer_history.json

# Resume
python run_sdlc.py --recover 123
```

---

## Configuration Problems

### Invalid YAML Syntax

**Symptom**: `yaml.scanner.ScannerError: while scanning...`

**Solution**:
```bash
# Validate YAML syntax
python -c "import yaml; yaml.safe_load(open('config/config.yaml'))"

# Common issues:
# - Tabs instead of spaces (use spaces!)
# - Unquoted special characters
# - Inconsistent indentation

# Use YAML linter
yamllint config/config.yaml
```

### Missing Configuration Values

**Symptom**: `KeyError: 'working_directory'`

**Solution**:
```bash
# Compare with example config
diff config/config.yaml config/config.yaml.example

# Ensure all required fields present:
# - framework.working_directory
# - agents.definitions_path
# - logging.level
```

### Agent Mapping Issues

**Symptom**: `Agent not found for role: product_specialist`

**Solution**:
```yaml
# Check config/agents_mapping.yaml has all required roles:

roles:
  product_specialist:
    agent_name: "Tanya"
  lead_developer:
    agent_name: "Cowboy"
  developer:
    agent_name: "Cowboy"
  code_reviewer:
    agent_name: "Colin"
  tester:
    agent_name: "Terry"
  qa_tester:
    agent_name: "Tony"
  engineering_manager:
    agent_name: "Claude"
```

---

## Agent Issues

### Agent Not Found

**Symptom**: `Agent 'Tanya' not found in definitions path`

**Solution**:
```bash
# Check agent definitions exist
ls -la /Users/shanespeering/.claude/agents/

# Should see:
# Tanya.md
# Cowboy.md
# Colin.md
# Terry.md
# Tony.md

# If missing, create agent definition:
cat > /Users/shanespeering/.claude/agents/Tanya.md << 'EOF'
# Tanya - Product Specialist

Product and business analyst specializing in requirements analysis and PRD creation.

## Capabilities
- Analyze user requirements
- Create comprehensive PRDs
- Define success criteria
EOF
```

### Agent Task Timeout

**Symptom**: `Agent task timed out after 60 minutes`

**Solution**:
```yaml
# Increase timeout for complex phases
# config/config.yaml

sdlc_phases:
  - name: "implementation"
    timeout_minutes: 480  # Increase from 240

  - name: "test_creation"
    timeout_minutes: 240  # Increase from 120
```

---

## Git Integration Problems

### Git Authentication Failed

**Symptom**: `fatal: Authentication failed`

**Solution**:
```bash
# Setup SSH key
ssh-keygen -t ed25519 -C "your_email@example.com"
ssh-add ~/.ssh/id_ed25519

# Add to GitHub
cat ~/.ssh/id_ed25519.pub
# Copy and add to GitHub Settings > SSH Keys

# Or use HTTPS with token
git config --global credential.helper store
```

### Cannot Create Branch

**Symptom**: `Error: branch 'feature/123-...' already exists`

**Solution**:
```bash
# Delete existing branch
git branch -D feature/123-your-feature

# Delete remote branch
git push origin --delete feature/123-your-feature

# Retry process
python run_sdlc.py --recover 123
```

### Detached HEAD State

**Symptom**: `You are in 'detached HEAD' state`

**Solution**:
```bash
# Return to main branch
git checkout main

# Clean up if needed
git reset --hard origin/main

# Restart process
python run_sdlc.py --issue 123
```

---

## API and Rate Limiting

### Rate Limit Exceeded

**Symptom**: `Error 429: Too Many Requests`

**Solution**:
```bash
# Check current rate limit settings
grep "rate_limiting" config/config.yaml

# Wait for rate limit to reset (1 minute)
sleep 60

# Resume
python run_sdlc.py --recover 123

# Or adjust rate limits:
```

```yaml
# config/config.yaml
rate_limiting:
  requests_per_minute: 40  # Lower from 50
  requests_per_hour: 2500  # Lower from 3000
```

### API Key Invalid

**Symptom**: `Error 401: Unauthorized`

**Solution**:
```bash
# Verify API key format
echo $ANTHROPIC_API_KEY | cut -c1-7
# Should print: sk-ant-

# Test API key
curl https://api.anthropic.com/v1/messages \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{"model":"claude-3-opus-20240229","max_tokens":10,"messages":[{"role":"user","content":"Hi"}]}'

# If fails, regenerate key at console.anthropic.com
```

### Network Timeout

**Symptom**: `requests.exceptions.Timeout: ...`

**Solution**:
```bash
# Check internet connectivity
ping api.anthropic.com

# Check firewall/proxy settings
echo $HTTP_PROXY
echo $HTTPS_PROXY

# If behind corporate proxy:
export HTTPS_PROXY=http://proxy.company.com:8080
```

---

## Context Management Issues

### Context File Corrupted

**Symptom**: `json.decoder.JSONDecodeError`

**Solution**:
```bash
# Backup corrupted file
cp context_storage/123/developer.json context_storage/123/developer.json.bad

# Remove corrupted file
rm context_storage/123/developer.json

# Resume will create fresh context
python run_sdlc.py --recover 123
```

### Context Not Persisting

**Symptom**: Agent loses context between phases

**Solution**:
```bash
# Check file permissions
ls -la context_storage/123/

# Ensure writable
chmod -R u+rw context_storage/

# Check disk space
df -h
# Ensure sufficient space available
```

---

## Build and Test Failures

### TypeScript Errors

**Symptom**: `TS2304: Cannot find name '...'`

**Solution**:
```bash
# Check TypeScript version
npx tsc --version

# Reinstall TypeScript
npm install -D typescript@latest

# Check tsconfig.json is valid
cat tsconfig.json

# Run type check
npx tsc --noEmit
```

### Missing Dependencies

**Symptom**: `Cannot find module '...'`

**Solution**:
```bash
# Install all dependencies
npm install

# If still failing, clear cache
rm -rf node_modules package-lock.json
npm install

# Check for peer dependency warnings
npm list
```

### Puppeteer Browser Crash

**Symptom**: `Error: Failed to launch the browser process`

**Solution**:
```bash
# Install browser
npx puppeteer browsers install chrome

# Linux - install dependencies
sudo apt-get install -y \
  libnss3 libatk1.0-0 libatk-bridge2.0-0 \
  libcups2 libdrm2 libxkbcommon0 libxcomposite1 \
  libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2

# Run in headless mode
# Set in test config:
puppeteer.launch({ headless: true, args: ['--no-sandbox'] })
```

---

## Performance Problems

### Slow Process Execution

**Symptom**: Process takes much longer than expected

**Diagnostic**:
```bash
# Check metrics
cat logs/123/metrics.json | jq '.phase_durations'

# Identify slow phases
```

**Solutions**:

**1. Reduce API calls:**
```yaml
# Use more efficient prompts
# Cache intermediate results
# Minimize context size
```

**2. Parallel execution:**
```python
# Enable parallel tasks (future feature)
# Or manually run independent processes concurrently
```

**3. Optimize build:**
```bash
# Use incremental builds
npm run build -- --incremental

# Cache dependencies
# Use faster build tools (esbuild, swc)
```

### High Memory Usage

**Symptom**: `MemoryError` or system slows down

**Solution**:
```bash
# Check memory usage
ps aux | grep python

# Reduce concurrent processes
```

```yaml
# config/config.yaml
framework:
  max_concurrent_processes: 3  # Lower from 10
```

```bash
# Increase swap space (Linux)
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

---

## Log Analysis

### Understanding Log Levels

```json
{
  "level": "DEBUG",    // Verbose details
  "level": "INFO",     // Normal operation
  "level": "WARNING",  // Potential issue
  "level": "ERROR",    // Failed operation
  "level": "CRITICAL"  // System failure
}
```

### Common Log Patterns

**Success Pattern:**
```bash
grep "Phase transition.*->.*complete" logs/123/process.log
```

**Error Pattern:**
```bash
grep -E "ERROR|CRITICAL" logs/123/process.log
```

**Rate Limit Pattern:**
```bash
grep "rate limit" logs/123/*.log
```

### Log Analysis Tools

```bash
# Pretty print JSON logs
cat logs/123/process.log | jq '.'

# Filter by level
cat logs/123/process.log | jq 'select(.level == "ERROR")'

# Extract error messages
cat logs/123/errors.log | jq -r '.message'

# Count errors by type
cat logs/123/errors.log | jq -r '.error_type' | sort | uniq -c

# Timeline of events
cat logs/123/process.log | jq -r '[.timestamp, .message] | @tsv'
```

---

## Recovery Procedures

### Recover from Failed Process

```bash
# 1. Check what failed
python run_sdlc.py --list

# Example output:
# Process ID: 123
#   Phase: implementation
#   Errors: 2

# 2. Review errors
cat logs/123/errors.log

# 3. Fix underlying issue (see specific error)

# 4. Resume
python run_sdlc.py --recover 123
```

### Manual State Correction

```python
# If state file is corrupted
from src.orchestration.process_state import ProcessState, ProcessStatePersistence

# Load state
persistence = ProcessStatePersistence(storage_dir="context_storage/process_states")
state = await persistence.load_state("123")

# Modify if needed
state.current_phase = SDLCPhase.IMPLEMENTATION  # Set correct phase
state.errors = []  # Clear old errors

# Save
await persistence.save_state(state)

# Resume
python run_sdlc.py --recover 123
```

### Nuclear Option: Full Reset

**WARNING: This deletes all progress!**

```bash
# Backup first
cp -r context_storage/123 context_storage/123.backup
cp -r logs/123 logs/123.backup
cp -r issues/issue-123-* issues-backup/

# Delete process state
rm -rf context_storage/123
rm -rf context_storage/process_states/123.json

# Clean logs
rm -rf logs/123

# Start fresh
python run_sdlc.py --issue 123
```

---

## Getting Help

### Self-Service Resources

1. **Check Documentation**
   - `documentation/USER_GUIDE.md`
   - `documentation/ARCHITECTURE.md`
   - `documentation/API_REFERENCE.md`
   - `documentation/CONFIGURATION.md`

2. **Search Logs**
   ```bash
   # Search all logs for error
   grep -r "your error message" logs/
   ```

3. **Check GitHub Issues**
   - Search existing issues
   - Check closed issues for solutions

### Requesting Help

When requesting help, provide:

1. **Framework version**
   ```bash
   cat README.md | grep "Version:"
   ```

2. **Complete error message**
   ```bash
   cat logs/123/errors.log
   ```

3. **Relevant configuration**
   ```bash
   cat config/config.yaml
   ```

4. **Steps to reproduce**
   - What command you ran
   - What you expected
   - What actually happened

5. **Environment details**
   ```bash
   python --version
   node --version
   npm --version
   uname -a
   ```

### Debug Mode

Enable verbose logging:

```yaml
# config/config.yaml
logging:
  level: "DEBUG"
  console_output: true
```

```bash
# Run with full output
python run_sdlc.py --issue 123 2>&1 | tee debug.log
```

---

## Appendix: Error Codes

| Code | Meaning | Action |
|------|---------|--------|
| E001 | Configuration invalid | Check config.yaml syntax |
| E002 | Requirements file not found | Verify file path and naming |
| E003 | Agent not found | Check agent definitions |
| E004 | API authentication failed | Verify API key |
| E005 | Rate limit exceeded | Wait and retry |
| E006 | Build failed | Check build output |
| E007 | Test failed | Review test logs |
| E008 | Git operation failed | Check Git status |
| E009 | Context overflow | Trigger summarization |
| E010 | Process timeout | Increase timeout limit |

---

**Last Updated:** 2025-10-05
**Version:** 1.0.0
**For API Reference:** See `documentation/API_REFERENCE.md`
