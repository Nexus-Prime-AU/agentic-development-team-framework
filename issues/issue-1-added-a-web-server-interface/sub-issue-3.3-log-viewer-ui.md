# Sub-Issue 3.3: Log Viewer UI

**Parent Issue:** #1 - Web Server Interface
**Phase:** 3 - Log Integration
**Estimated Time:** 1.5 Claude hours
**Assigned To:** Fiona (UI/UX Developer)

## Description

Create an in-browser log viewer that displays SDLC process logs in a readable, searchable modal overlay. The viewer should include syntax highlighting for log levels, auto-scroll for running processes, and search functionality for debugging.

## Technical requirements

**Log viewer features:**

1. **Modal Overlay**
   - Opens when "View Logs" button clicked
   - Overlays dashboard with dark background
   - Responsive sizing (80% viewport width/height)
   - Close with [×] button, Esc key, or background click

2. **Log Display**
   - Monospace font for readability
   - Syntax highlighting by log level
   - Line numbers (optional toggle)
   - Timestamps highlighted
   - Markers ([PHASE], [AGENT], etc.) highlighted

3. **Auto-scroll**
   - For running processes, auto-scroll to bottom
   - Toggle button to disable auto-scroll
   - Re-enable when user scrolls to bottom
   - Smooth scrolling animation

4. **Search/Filter**
   - Search input at top of viewer
   - Highlight matching text
   - Jump to next/previous match
   - Filter by log level (INFO, WARNING, ERROR)
   - Clear filters button

5. **Real-time Updates**
   - For running processes, fetch new logs every 2 seconds
   - Append new content without flickering
   - Show "Loading..." indicator during fetch
   - Maintain scroll position if auto-scroll disabled

6. **Actions**
   - Copy all logs to clipboard button
   - Download logs as text file button
   - Refresh logs button

## UI specifications

**Modal layout:**
```
┌────────────────────────────────────────────────────────────────┐
│ Logs: my-project                                          [×]  │
├────────────────────────────────────────────────────────────────┤
│ [Search: ___________] [🔍] [Filter: All ▼] [📋 Copy] [↓ Down] │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1  2025-10-08 10:30:00.000 [PHASE] Requirements              │
│  2  2025-10-08 10:30:00.100 [AGENT] Tanya                     │
│  3  Product Specialist (Tanya) - Creating PRD...              │
│  4  ✅ PRD created for issue #1                               │
│  5  2025-10-08 10:32:00.200 [TIMING] agent=Tanya task="..."  │
│  6  2025-10-08 10:32:00.300 [PHASE] Planning                  │
│  7  2025-10-08 10:32:00.400 [AGENT] Cowboy                    │
│  8  Lead Developer (Cowboy) - Creating tasks...               │
│  ...                                                            │
│                                                                 │
│                                                                 │
├────────────────────────────────────────────────────────────────┤
│ [Auto-scroll: ON] [Refresh]                        [Close]    │
└────────────────────────────────────────────────────────────────┘
```

**Syntax highlighting colors:**
- Timestamps: Gray (#6B7280)
- `[PHASE]`: Blue (#3B82F6)
- `[AGENT]`: Green (#10B981)
- `[TIMING]`: Purple (#8B5CF6)
- `[ERROR]`: Red (#EF4444)
- `[COMPLETE]`: Green (#10B981)
- Regular text: Default (#1F2937)

**Search highlighting:**
- Matched text: Yellow background (#FEF3C7)
- Current match: Orange background (#FED7AA)

## JavaScript implementation

```javascript
class LogViewer {
  constructor(projectId) {
    this.projectId = projectId;
    this.autoScroll = true;
    this.updateInterval = null;
    this.searchTerm = '';
    this.currentMatch = 0;
    this.matches = [];
  }

  async open() {
    // Show modal
    document.getElementById('log-viewer').style.display = 'block';

    // Load logs
    await this.loadLogs();

    // Start auto-refresh for running processes
    if (this.isRunning()) {
      this.startAutoRefresh();
    }

    // Attach event listeners
    this.attachListeners();

    // Scroll to bottom
    if (this.autoScroll) {
      this.scrollToBottom();
    }
  }

  close() {
    // Stop auto-refresh
    this.stopAutoRefresh();

    // Hide modal
    document.getElementById('log-viewer').style.display = 'none';

    // Clear state
    this.reset();
  }

  async loadLogs() {
    const response = await fetch(`/api/projects/${this.projectId}/logs`);
    const data = await response.json();

    // Render logs with syntax highlighting
    this.render(data.logs);
  }

  render(logs) {
    const container = document.getElementById('log-content');

    // Apply syntax highlighting
    const highlighted = this.highlightSyntax(logs);

    // Apply search highlighting if active
    const withSearch = this.searchTerm
      ? this.highlightSearch(highlighted)
      : highlighted;

    // Update DOM
    container.innerHTML = withSearch;

    // Update scroll position
    if (this.autoScroll) {
      this.scrollToBottom();
    }
  }

  highlightSyntax(text) {
    // Highlight timestamps
    text = text.replace(
      /(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3})/g,
      '<span class="timestamp">$1</span>'
    );

    // Highlight markers
    text = text.replace(/(\[PHASE\])/g, '<span class="marker-phase">$1</span>');
    text = text.replace(/(\[AGENT\])/g, '<span class="marker-agent">$1</span>');
    text = text.replace(/(\[TIMING\])/g, '<span class="marker-timing">$1</span>');
    text = text.replace(/(\[ERROR\])/g, '<span class="marker-error">$1</span>');
    text = text.replace(/(\[COMPLETE\])/g, '<span class="marker-complete">$1</span>');

    return text;
  }

  highlightSearch(text) {
    if (!this.searchTerm) return text;

    // Escape regex special characters
    const escaped = this.searchTerm.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const regex = new RegExp(escaped, 'gi');

    // Find all matches
    this.matches = [];
    text = text.replace(regex, (match, offset) => {
      this.matches.push(offset);
      return `<mark>${match}</mark>`;
    });

    return text;
  }

  search(term) {
    this.searchTerm = term;
    this.currentMatch = 0;
    this.loadLogs(); // Re-render with highlights
  }

  nextMatch() {
    if (this.matches.length === 0) return;
    this.currentMatch = (this.currentMatch + 1) % this.matches.length;
    this.scrollToMatch(this.currentMatch);
  }

  scrollToBottom() {
    const container = document.getElementById('log-content');
    container.scrollTop = container.scrollHeight;
  }

  toggleAutoScroll() {
    this.autoScroll = !this.autoScroll;
    this.updateToggleButton();
  }

  startAutoRefresh() {
    this.updateInterval = setInterval(() => {
      this.loadLogs();
    }, 2000);
  }

  stopAutoRefresh() {
    if (this.updateInterval) {
      clearInterval(this.updateInterval);
      this.updateInterval = null;
    }
  }

  async copyToClipboard() {
    const response = await fetch(`/api/projects/${this.projectId}/logs`);
    const data = await response.json();
    await navigator.clipboard.writeText(data.logs);
    // Show success message
    this.showNotification('Logs copied to clipboard');
  }

  async downloadLogs() {
    const response = await fetch(`/api/projects/${this.projectId}/logs`);
    const data = await response.json();

    // Create download link
    const blob = new Blob([data.logs], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${data.project_name}_logs.txt`;
    a.click();
    URL.revokeObjectURL(url);
  }
}
```

## API endpoint needed

**GET /api/projects/{id}/logs**
- Request: None
- Response:
  ```json
  {
    "project_id": "uuid",
    "project_name": "my-project",
    "logs": "full log content as string",
    "size_bytes": 1234567,
    "last_modified": "2025-10-08T10:45:30Z"
  }
  ```

## Success criteria

- [ ] "View Logs" button opens log viewer modal
- [ ] Modal overlays dashboard with dark background
- [ ] Modal closes with [×] button
- [ ] Modal closes with Esc key
- [ ] Modal closes when clicking background
- [ ] Logs displayed in monospace font
- [ ] Timestamps highlighted in gray
- [ ] Markers ([PHASE], [AGENT], etc.) highlighted with correct colors
- [ ] Error markers highlighted in red
- [ ] Search input filters/highlights matching text
- [ ] Search highlighting works case-insensitive
- [ ] Can jump to next/previous match
- [ ] Filter dropdown filters by log level
- [ ] Auto-scroll enabled by default for running processes
- [ ] Auto-scroll disabled for completed processes
- [ ] Can toggle auto-scroll on/off
- [ ] Auto-scroll re-enables when scrolling to bottom manually
- [ ] For running processes, logs update every 2 seconds
- [ ] New content appended without flickering
- [ ] Copy button copies logs to clipboard
- [ ] Download button downloads logs as .txt file
- [ ] Refresh button manually reloads logs
- [ ] Scroll position maintained when auto-scroll disabled
- [ ] Large logs (100MB+) render without freezing browser
- [ ] Line numbers displayed (if enabled)
- [ ] Syntax highlighting doesn't break on malformed lines

## Testing notes

Terry should create Puppeteer tests that:
1. Click "View Logs" button
2. Verify modal opens
3. Verify logs are displayed with syntax highlighting
4. Test search functionality
5. Test auto-scroll toggle
6. Test copy to clipboard
7. Test download logs
8. Test close modal (button, Esc, background click)
9. Test with running vs. completed project
10. Test with large log file (performance)
11. Take screenshots of viewer in different states

## Dependencies

- Sub-issue 2.1 (Dashboard UI) - "View Logs" button
- Sub-issue 3.1 (Log Parser) - log content
- Sub-issue 1.3 (Data Store) - project metadata

## Files to create/modify

**Create:**
- `/web/static/css/log-viewer.css` - Log viewer styles
- `/web/static/js/log-viewer.js` - Log viewer JavaScript

**Modify:**
- `/web/static/index.html` - Add log viewer modal HTML
- `/web/server/app.py` - Add `/api/projects/{id}/logs` endpoint
- `/web/static/js/dashboard.js` - Integrate log viewer

## Notes

- Large logs can freeze browser - consider virtualization
- Use CSS for syntax highlighting (not JS) for performance
- Auto-scroll should be smooth, not jarring
- Search should be fast even with large logs
- Consider lazy loading for very large files
- Copy/download useful for sharing logs with team
- Syntax highlighting makes logs much more readable
