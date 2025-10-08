# Autonomous SDLC Framework - Quick Start Guide

Get started with the Autonomous SDLC Framework in 5 minutes.

## Installation

### 1. Install Dependencies

```bash
cd "/Users/shanespeering/Dev/dev team 1a"
python -m venv venv
source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

### 2. Configure API Key

```bash
# Set your Anthropic API key
export ANTHROPIC_API_KEY="your-api-key-here"

# Or create .env file
echo "ANTHROPIC_API_KEY=your-api-key-here" > .env
```

### 3. Verify Configuration

```bash
# Check config files are valid
python -c "from src.config.config_loader import load_config; config = load_config(); print('✓ Configuration loaded successfully')"
```

## Usage

### Create a Requirements File

Create a file in `requirements/` directory:

```bash
cat > requirements/001.txt << 'EOF'
Title: Add User Login Feature

## Requirements
Create a user authentication system with:
- Email/password login
- Session management
- Password reset

## Success Criteria
- Users can log in with valid credentials
- Invalid login shows error message
- Sessions persist across browser refresh
- Password reset email is sent

## Additional Instructions
Use JWT tokens for sessions
Follow OWASP security guidelines
EOF
```

### Run the Framework (Coming in Phase 2)

```python
# This will be available after Phase 2 implementation
from src.orchestration.orchestrator import SDLCOrchestrator

orchestrator = SDLCOrchestrator()
orchestrator.run()
```

### Monitor Progress

```bash
# Watch process logs
tail -f logs/001/process.log

# Check errors
tail -f logs/001/errors.log
```

## Requirements File Format

### Minimal Example

```
Title: Feature Title

Description of what needs to be built.

Success Criteria:
- Criterion 1
- Criterion 2
```

### Complete Example

```
Title: Comprehensive Feature

## Description
Detailed description of the feature...

## Requirements
- Functional requirement 1
- Functional requirement 2
- Non-functional requirement

## Success Criteria
- Screenshot-verifiable criterion 1
- Screenshot-verifiable criterion 2
- Screenshot-verifiable criterion 3

## Additional Instructions
Special notes or constraints...
```

## Configuration

### Quick Config Changes

Edit `config/config.yaml`:

```yaml
# Adjust log level
logging:
  level: "DEBUG"  # For more verbose output

# Change timeouts
sdlc_phases:
  - name: "implementation"
    timeout_minutes: 120  # Increase if needed

# Enable auto-push
git:
  auto_push: true
```

### Agent Mapping

Edit `config/agents_mapping.yaml` to assign different agents:

```yaml
roles:
  developer:
    agent_name: "YourCustomDeveloper"  # Change default
```

## Common Operations

### Check Status

```bash
# List requirements files
ls -la requirements/

# Check latest logs
ls -lt logs/*/process.log | head -1

# View completion reports
find issues/ -name "completion-report.md"
```

### View Results

```bash
# After completion, check:
cat issues/issue-001-feature-name/completion-report.md

# View screenshots
open screenshots/001/
```

### Cleanup

```bash
# Remove logs (optional)
rm -rf logs/*/

# Remove context storage (optional)
rm -rf context_storage/*/
```

## Directory Quick Reference

```
requirements/     → Place {NUMBER}.txt files here
logs/            → Check {NUMBER}/ for process logs
issues/          → Find completion reports here
screenshots/     → Success criteria evidence
config/          → Edit framework settings
```

## Troubleshooting

### Configuration Error

```bash
# Validate configuration
python -c "from src.config.config_loader import load_config; load_config()"
```

### Import Errors

```bash
# Ensure virtual environment is activated
which python  # Should show venv path

# Reinstall dependencies
pip install -r requirements.txt
```

### Git Errors

```bash
# Verify Git is working
cd your-project-repo
git status

# Check Git configuration
git config --list
```

## What's Available Now (Phase 1)

✅ Configuration system
✅ Logging infrastructure
✅ Requirements file parsing
✅ Git integration utilities
✅ Directory structure

## Coming Soon

⏳ Phase 2: Agent integration and communication
⏳ Phase 3: SDLC orchestration
⏳ Phase 4: Context management and error handling
⏳ Phase 5: Testing and production deployment

## Need Help?

1. **Check logs**: `logs/{ISSUE_NUMBER}/process.log`
2. **Review docs**: `README.md` and `architecture.md`
3. **Examine config**: `config/config.yaml`

## Example Workflow (After Phase 2)

```bash
# 1. Create requirements
echo "Your requirements..." > requirements/123.txt

# 2. Framework runs automatically (or trigger manually)
python run_sdlc.py

# 3. Monitor progress
tail -f logs/123/process.log

# 4. Review results
cat issues/issue-123-feature-name/completion-report.md
open screenshots/123/

# 5. Merge code (if validated)
cd your-project-repo
git checkout feature/123-feature-name
git merge main
```

---

**Quick Start Version**: 1.0
**Framework Version**: 1.0.0 (Phase 1)
**Last Updated**: 2025-10-05
