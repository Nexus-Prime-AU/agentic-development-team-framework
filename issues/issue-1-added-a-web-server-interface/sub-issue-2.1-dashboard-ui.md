# Sub-Issue 2.1: Dashboard UI Implementation

**Parent Issue:** #1 - Web Server Interface
**Phase:** 2 - Core Interface
**Estimated Time:** 2 Claude hours
**Assigned To:** Fiona (UI/UX Developer)

## Description

Build the main dashboard HTML/CSS/JavaScript interface that displays running projects in a table format. This is the primary user interface where operators will spend most of their time monitoring projects. The design should be clean, scannable, and update automatically.

## Technical requirements

**HTML structure:**
- Single-page application (no page reloads)
- Semantic HTML5 elements
- Responsive table layout
- Modal overlay for dialogs
- Accessibility: ARIA labels, keyboard navigation

**CSS styling:**
- Modern, clean design
- Color-coded status badges
- Responsive design (1280px+ laptop screens)
- Use CSS Grid or Flexbox for layout
- Smooth transitions and hover states
- Consider using TailwindCSS or similar utility framework

**JavaScript functionality:**
- Fetch project data from `/api/projects` endpoint
- Update table every 5 seconds (auto-refresh)
- Manual refresh button
- Sort table by columns
- Filter by status
- Elapsed time updates every second
- No jQuery - vanilla JS or modern framework (React/Vue optional)

**Dashboard components:**

1. **Header**
   - Title: "SDLC Framework Manager"
   - "Start New Project" button (primary CTA)
   - Manual refresh button
   - Status filter dropdown

2. **Projects Table**
   - Columns: Project Name, Status, Phase, Turns, Elapsed Time, Actions
   - Empty state: "No projects yet. Click Start New Project to begin."
   - Color-coded status badges
   - Progress bars for turn usage
   - Action buttons: View Logs, Kill

3. **Loading States**
   - Spinner during initial load
   - Subtle loading indicator during refresh
   - Disabled buttons during operations

## UI specifications

**Status badge colors:**
- Running: Green (#10B981)
- Complete: Blue (#3B82F6)
- Error: Red (#EF4444)
- Killed: Gray (#6B7280)

**Table layout:**
```
| Project Name | Status    | Phase       | Turns      | Time    | Actions        |
|--------------|-----------|-------------|------------|---------|----------------|
| my-project   | [Running] | Development | 120 / 200  | 15m 30s | [Logs] [Kill]  |
| project-2    | [Complete]| Complete    | 180 / 200  | 42m 15s | [Logs]         |
```

**Turn usage progress bar:**
- Green: 0-70% usage
- Yellow: 71-90% usage
- Red: 91-100% usage

**Elapsed time format:**
- Under 60s: "30s"
- Under 60m: "5m 30s"
- Over 60m: "1h 15m 30s"
- Updates every second (not just on refresh)

## Empty state

When no projects exist:
```
┌─────────────────────────────────────────┐
│  No projects running                     │
│                                          │
│  Click "Start New Project" to begin     │
│  managing your SDLC processes           │
└─────────────────────────────────────────┘
```

## JavaScript structure

```javascript
class Dashboard {
  constructor() {
    this.projects = [];
    this.autoRefreshInterval = null;
    this.filter = 'all';
    this.sortBy = 'start_time';
    this.sortDesc = true;
  }

  async init() {
    await this.loadProjects();
    this.render();
    this.startAutoRefresh();
    this.attachEventListeners();
  }

  async loadProjects() {
    const response = await fetch('/api/projects');
    this.projects = await response.json();
  }

  render() {
    // Update DOM with current projects
  }

  startAutoRefresh() {
    this.autoRefreshInterval = setInterval(() => {
      this.loadProjects().then(() => this.render());
    }, 5000);
  }

  updateElapsedTimes() {
    // Update elapsed time every second
  }

  filterProjects(status) {
    this.filter = status;
    this.render();
  }

  sortProjects(column) {
    // Toggle sort direction if same column
    this.sortBy = column;
    this.render();
  }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
  const dashboard = new Dashboard();
  dashboard.init();
});
```

## Success criteria

- [ ] Dashboard loads and displays within 2 seconds
- [ ] Empty state shown when no projects exist
- [ ] Projects table displays all running/completed projects
- [ ] Status badges are color-coded correctly
- [ ] Turn usage shows as "X / Y" format with progress bar
- [ ] Elapsed time updates every second
- [ ] Auto-refresh fetches new data every 5 seconds
- [ ] Manual refresh button works immediately
- [ ] Filter dropdown filters by status correctly
- [ ] Clicking column headers sorts table
- [ ] Sort direction indicator (arrow) shown on active column
- [ ] "View Logs" button exists for all projects
- [ ] "Kill" button exists for running projects only
- [ ] "Kill" button disabled for completed/killed projects
- [ ] Hover states on buttons are clear
- [ ] Table is readable and scannable
- [ ] Responsive design works on 1280px+ screens
- [ ] No horizontal scrolling required
- [ ] Page maintains state during auto-refresh (no flicker)
- [ ] Loading indicator shown during refresh
- [ ] Accessibility: Can navigate with keyboard
- [ ] Accessibility: Screen reader compatible

## Testing notes

Terry should create Puppeteer tests that:
1. Open dashboard in headless browser
2. Verify empty state shows when no projects
3. Verify table renders with mock project data
4. Verify status badges have correct colors
5. Verify auto-refresh triggers every 5 seconds
6. Verify manual refresh button works
7. Verify filter dropdown filters correctly
8. Verify sorting works on each column
9. Verify elapsed time updates every second
10. Verify buttons are enabled/disabled appropriately
11. Take screenshots of each state for visual regression

## Dependencies

- Sub-issue 1.1 (Web Server Foundation) - needs API endpoints
- Sub-issue 1.3 (Data Store) - API must return project data

## Files to create/modify

**Create:**
- `/web/static/index.html` - Main dashboard HTML
- `/web/static/css/dashboard.css` - Dashboard styles
- `/web/static/js/dashboard.js` - Dashboard JavaScript
- `/web/tests/test_dashboard_ui.py` - Puppeteer UI tests

**Modify:**
- None

## Design mockup

```
┌────────────────────────────────────────────────────────────────────┐
│ SDLC Framework Manager                    [🔄 Refresh] [+ Start]   │
├────────────────────────────────────────────────────────────────────┤
│ Filter: [All ▼]                                                    │
├────────────────────────────────────────────────────────────────────┤
│ Project Name  │ Status    │ Phase       │ Turns       │ Time       │
│               │           │             │             │            │
│ my-project    │ ● Running │ Development │ ▓▓▓░░ 60%  │ 15m 30s   │
│               │           │             │ 120 / 200   │ [Logs][X] │
│               │           │             │             │            │
│ client-app    │ ● Complete│ Complete    │ ▓▓▓▓░ 90%  │ 42m 15s   │
│               │           │             │ 180 / 200   │ [Logs]    │
└────────────────────────────────────────────────────────────────────┘
```

## Notes

- Focus on usability - operators will use this frequently
- Clean, minimal design reduces cognitive load
- Auto-refresh should be smooth (no jarring updates)
- Consider using CSS animations for status changes
- Keep JavaScript simple and maintainable
- Progressive enhancement: works without JS for basic viewing
- Consider dark mode for future iteration
