# Sub-Issue 2.2: Project Start Dialog

**Parent Issue:** #1 - Web Server Interface
**Phase:** 2 - Core Interface
**Estimated Time:** 1.5 Claude hours
**Assigned To:** Fiona (UI/UX Developer)

## Description

Create the "Start New Project" dialog that allows users to configure and launch a new SDLC process. This includes a file picker for selecting the project directory, Git detection, turn allocation input, and validation before launching.

## Technical requirements

**Dialog components:**

1. **File Picker**
   - Browse button to select directory
   - Display selected path
   - Validate path exists and is accessible
   - Show error if invalid path

2. **Git Detection**
   - Auto-detect if directory has `.git` folder
   - Display result: "Git Repository: Yes" or "No"
   - Option to override auto-detection

3. **Turn Allocation**
   - Numeric input field
   - Default value: 200
   - Quick-select buttons: 200, 400
   - Range: 50-1000
   - Validation for invalid values

4. **Requirements Validation**
   - Check for `/requirements/` folder
   - List found requirement files
   - Show error if no requirements found

5. **Action Buttons**
   - "Start" button (primary)
   - "Cancel" button (secondary)
   - Disable "Start" until validation passes

**Dialog flow:**
1. User clicks "Start New Project" button
2. Dialog opens as modal overlay
3. User selects project directory
4. System validates directory and detects Git
5. User sets turn allocation
6. System validates requirements exist
7. User clicks "Start"
8. Loading indicator shown
9. API call to `/api/projects` with project config
10. Dialog closes on success
11. New project appears in dashboard

**File picker implementation:**
- Use HTML5 `<input type="file" webkitdirectory>` for directory selection
- Alternative: Text input with path validation
- Show selected path in read-only text field
- Clear button to reset selection

## UI specifications

**Dialog layout:**
```
┌──────────────────────────────────────────────┐
│  Start New Project                      [×]   │
├──────────────────────────────────────────────┤
│                                               │
│  Project Directory                            │
│  ┌────────────────────────────┐              │
│  │ /Users/user/my-project    │ [Browse]      │
│  └────────────────────────────┘              │
│  ✓ Git Repository: Yes                       │
│                                               │
│  Turn Allocation                              │
│  ┌─────┐                                      │
│  │ 200 │  [200] [400]                         │
│  └─────┘                                      │
│  ℹ️ Turns control how much work the agents   │
│     can do. Start with 200 for most projects.│
│                                               │
│  Requirements: ✓ Found 1 requirement file    │
│  • 1.txt                                      │
│                                               │
│  [Cancel]              [Start Process]        │
│                                               │
└──────────────────────────────────────────────┘
```

**Error states:**

Invalid path:
```
┌────────────────────────────┐
│ /invalid/path             │
└────────────────────────────┘
❌ Directory does not exist or is not accessible
```

Missing requirements:
```
❌ No requirements found
   Please create /requirements/ folder with .txt files
```

Invalid turn allocation:
```
┌─────┐
│ 50  │
└─────┘
⚠️ Turn allocation must be between 50 and 1000
```

## JavaScript implementation

```javascript
class ProjectStartDialog {
  constructor() {
    this.projectPath = null;
    this.gitEnabled = false;
    this.maxTurns = 200;
    this.isValid = false;
  }

  open() {
    // Show modal overlay
    document.getElementById('project-dialog').style.display = 'block';
  }

  close() {
    // Hide modal and reset form
    document.getElementById('project-dialog').style.display = 'none';
    this.reset();
  }

  async onDirectorySelected(path) {
    this.projectPath = path;
    await this.validateDirectory();
    await this.detectGit();
    await this.checkRequirements();
    this.updateUI();
  }

  async validateDirectory() {
    const response = await fetch(`/api/validate-directory`, {
      method: 'POST',
      body: JSON.stringify({ path: this.projectPath })
    });
    const result = await response.json();
    return result.valid;
  }

  async detectGit() {
    const response = await fetch(`/api/detect-git`, {
      method: 'POST',
      body: JSON.stringify({ path: this.projectPath })
    });
    const result = await response.json();
    this.gitEnabled = result.git_enabled;
  }

  async checkRequirements() {
    const response = await fetch(`/api/check-requirements`, {
      method: 'POST',
      body: JSON.stringify({ path: this.projectPath })
    });
    const result = await response.json();
    return result.requirements_found;
  }

  async startProject() {
    if (!this.isValid) return;

    const response = await fetch('/api/projects', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        path: this.projectPath,
        git_enabled: this.gitEnabled,
        max_turns: this.maxTurns
      })
    });

    if (response.ok) {
      this.close();
      // Refresh dashboard
      dashboard.loadProjects();
    }
  }
}
```

## Backend API endpoints needed

**POST /api/validate-directory**
- Request: `{ "path": "/path/to/project" }`
- Response: `{ "valid": true }`
- Checks if path exists and is accessible

**POST /api/detect-git**
- Request: `{ "path": "/path/to/project" }`
- Response: `{ "git_enabled": true }`
- Checks for `.git` folder

**POST /api/check-requirements**
- Request: `{ "path": "/path/to/project" }`
- Response: `{ "requirements_found": true, "files": ["1.txt", "2.txt"] }`
- Lists requirement files found

**POST /api/projects** (already exists)
- Request: `{ "path": "/path", "git_enabled": true, "max_turns": 200 }`
- Response: `{ "id": "uuid", "status": "starting" }`
- Launches new SDLC process

## Success criteria

- [ ] "Start New Project" button opens dialog modal
- [ ] Dialog overlay dims background
- [ ] Dialog can be closed with [×] button or Cancel button
- [ ] Dialog closes when clicking outside (on overlay)
- [ ] File picker allows directory selection
- [ ] Selected path is displayed in read-only field
- [ ] Invalid path shows error message
- [ ] Git detection runs automatically after path selection
- [ ] Git status displays correctly (Yes/No)
- [ ] Turn allocation defaults to 200
- [ ] Quick-select buttons (200, 400) update input
- [ ] Turn input validates range (50-1000)
- [ ] Invalid turn value shows error message
- [ ] Requirements validation runs after path selection
- [ ] Found requirement files are listed
- [ ] Missing requirements shows error message
- [ ] "Start" button disabled until validation passes
- [ ] "Start" button shows loading spinner during launch
- [ ] Success launches process and closes dialog
- [ ] Error during launch shows error message
- [ ] Dialog state resets after closing
- [ ] Keyboard navigation works (Tab, Enter, Esc)
- [ ] Accessible labels and ARIA attributes

## Testing notes

Terry should create Puppeteer tests that:
1. Click "Start New Project" button
2. Verify dialog opens
3. Select valid project directory
4. Verify Git detection works
5. Enter turn allocation
6. Verify validation passes
7. Click Start button
8. Verify project appears in dashboard
9. Test error states (invalid path, no requirements)
10. Test Cancel button
11. Test closing with Esc key
12. Take screenshots of dialog states

## Dependencies

- Sub-issue 2.1 (Dashboard UI) - button to open dialog
- Sub-issue 1.2 (Process Manager) - launches process
- Sub-issue 1.3 (Data Store) - stores project data

## Files to create/modify

**Create:**
- `/web/static/css/dialog.css` - Dialog styles
- `/web/static/js/dialog.js` - Dialog JavaScript

**Modify:**
- `/web/static/index.html` - Add dialog HTML
- `/web/server/app.py` - Add validation API endpoints
- `/web/static/js/dashboard.js` - Integrate dialog

## Notes

- File picker UX varies by browser - test in Chrome, Firefox, Safari
- Consider alternative: text input with path validation
- Validation should happen on backend, not just frontend
- Show helpful error messages to guide user
- Quick-select buttons reduce friction for common values
- Loading state prevents double-clicking Start button
