# Phase 2 UI Testing Guide

## Manual Testing Instructions

### Prerequisites
1. Start the web server:
   ```bash
   cd "/Users/shanespeering/Dev/dev team 1a"
   python -m src.web_server.app
   ```

2. Open browser to: `http://localhost:5000`

### Test Scenarios

#### 1. Dashboard Initial Load
- **Expected:** Empty state displays
- **Verify:**
  - "No projects yet" message shown
  - "Start New Project" button visible and clickable
  - Page loads within 2 seconds
  - No console errors

#### 2. Start Project Dialog
- **Steps:**
  1. Click "Start New Project" button
  2. Verify dialog opens with fade animation
  3. Check all form fields present

- **Expected:**
  - Modal overlay dims background
  - Focus moves to project path input
  - Close button (X) visible
  - Cancel button visible
  - Submit button enabled

#### 3. Dialog Close Interactions
- **Test each method:**
  1. Click X button → Dialog closes
  2. Click Cancel button → Dialog closes
  3. Click background overlay → Dialog closes
  4. Press Escape key → Dialog closes

- **Verify:** Form resets after each close

#### 4. Form Validation
- **Test empty path:**
  1. Leave path empty
  2. Click "Start Project"
  3. **Expected:** Field-level error shown

- **Test invalid turns:**
  1. Enter 0 or negative number
  2. Click "Start Project"
  3. **Expected:** Validation error shown

#### 5. Quick Select Buttons
- **Steps:**
  1. Click "100" button
  2. Verify input updates to 100
  3. Click "200" button
  4. Verify input updates to 200

#### 6. Create Project (Success)
- **Steps:**
  1. Enter valid absolute path (e.g., `/tmp/test-project`)
  2. Check "Use Git" checkbox
  3. Set max turns to 100
  4. Click "Start Project"

- **Expected:**
  - Button shows "Starting..." with spinner
  - Button disabled during submission
  - Dialog closes on success
  - Dashboard refreshes
  - New project appears in table

#### 7. Create Project (Error)
- **Steps:**
  1. Enter invalid path (e.g., `/nonexistent/path`)
  2. Click "Start Project"

- **Expected:**
  - Error message displayed in form
  - Dialog stays open
  - User can correct and retry

#### 8. Projects Table Display
- **After creating project, verify:**
  - Project name shown
  - Full path shown (truncated with tooltip)
  - Status badge is green with "Running" text
  - Status indicator pulses
  - Start time formatted correctly
  - Duration updates every second
  - "View Logs" button present
  - "Kill" button present

#### 9. Auto-Refresh
- **Steps:**
  1. Wait 3 seconds
  2. Observe network tab

- **Expected:**
  - GET /api/projects called every 3 seconds
  - Table updates smoothly without flicker
  - No scroll position jumps

#### 10. Manual Refresh
- **Steps:**
  1. Click "Refresh" button
  2. Observe network tab

- **Expected:**
  - Immediate GET /api/projects call
  - Loading indicator briefly shown
  - Table updates

#### 11. View Logs
- **Steps:**
  1. Click "Logs" button for a project
  2. Wait for modal

- **Expected:**
  - Modal opens with log content
  - Logs displayed in monospace font
  - Close button works
  - Background click closes modal

#### 12. Kill Project
- **Steps:**
  1. Click "Kill" button
  2. Confirm in dialog

- **Expected:**
  - Confirmation prompt shown
  - After confirm, DELETE request sent
  - Project status updates to "Killed"
  - Status badge turns gray
  - "Kill" button disappears

#### 13. Duration Updates
- **Steps:**
  1. Watch a project for 60+ seconds

- **Expected:**
  - Duration updates every second
  - Format changes: "59s" → "1m 0s" → "1m 30s"
  - No page refresh needed

#### 14. Error Handling
- **Simulate network error:**
  1. Stop the server
  2. Wait for auto-refresh

- **Expected:**
  - Error message displayed at top
  - "Failed to load projects" shown
  - Error auto-hides after 5 seconds

#### 15. Keyboard Navigation
- **Steps:**
  1. Tab through all interactive elements
  2. Open dialog with Enter
  3. Tab through form fields
  4. Close with Escape

- **Expected:**
  - All elements reachable
  - Focus indicators visible
  - Logical tab order

#### 16. Accessibility
- **Screen reader testing:**
  - All buttons have labels
  - Form inputs have labels
  - Error messages announced
  - Dialog has proper ARIA attributes

#### 17. Responsive Design
- **Resize browser:**
  1. Test at 1920px width
  2. Test at 1280px width

- **Expected:**
  - Layout adapts smoothly
  - No horizontal scrolling
  - All content readable

#### 18. Multiple Projects
- **Steps:**
  1. Create 3-5 projects

- **Expected:**
  - All projects shown in table
  - Sorted by creation time (newest first)
  - Each has correct status
  - Each has own actions

## Expected UI States

### Empty State
```
┌─────────────────────────────────────┐
│ SDLC Framework Manager   [↻] [+]   │
├─────────────────────────────────────┤
│                                     │
│         [Document Icon]             │
│                                     │
│      No projects yet                │
│                                     │
│  Click "Start New Project" to begin │
│  managing your SDLC processes       │
│                                     │
└─────────────────────────────────────┘
```

### Projects Table
```
┌──────────────────────────────────────────────────────────┐
│ SDLC Framework Manager               [↻ Refresh] [+ Start]│
├──────────────────────────────────────────────────────────┤
│ Name    │ Path      │ Status    │ Start Time │ Duration  │
│ my-proj │ /tmp/...  │ ● Running │ 2:30 PM    │ 15m 30s  │
│         │           │           │            │ [Logs][X] │
└──────────────────────────────────────────────────────────┘
```

### Start Dialog
```
┌─────────────────────────────────┐
│ Start New Project          [×]  │
├─────────────────────────────────┤
│                                 │
│ Project Directory               │
│ [/absolute/path/to/project    ] │
│ Enter the absolute path...      │
│                                 │
│ □ Use Git (enable version...)   │
│                                 │
│ Max Turns                       │
│ [100] [100] [200]               │
│ Controls how many iterations... │
│                                 │
│ [Cancel]      [Start Project]   │
└─────────────────────────────────┘
```

## Browser Testing Matrix

| Feature                | Chrome | Firefox | Safari | Edge |
|------------------------|--------|---------|--------|------|
| Dashboard load         | ✓      | ✓       | ✓      | ✓    |
| Dialog animations      | ✓      | ✓       | ✓      | ✓    |
| Auto-refresh           | ✓      | ✓       | ✓      | ✓    |
| Form validation        | ✓      | ✓       | ✓      | ✓    |
| Keyboard navigation    | ✓      | ✓       | ✓      | ✓    |
| Logs modal             | ✓      | ✓       | ✓      | ✓    |

## Performance Benchmarks

- **Initial load:** < 2 seconds
- **API response:** < 500ms
- **Auto-refresh impact:** Negligible
- **Dialog open:** < 100ms
- **Table render (10 projects):** < 50ms

## Common Issues

### Issue: Dashboard shows empty state but projects exist
- **Cause:** API not returning data
- **Fix:** Check server logs, verify data store

### Issue: Auto-refresh not working
- **Cause:** JavaScript error in console
- **Fix:** Check browser console for errors

### Issue: Dialog won't close
- **Cause:** Event listener not attached
- **Fix:** Reload page, check console

### Issue: Form submission fails
- **Cause:** Path validation error
- **Fix:** Use absolute path, check path exists

## Screenshots to Capture

For documentation and visual regression:
1. Empty state
2. Projects table with 3 projects
3. Running project (green badge)
4. Complete project (blue badge)
5. Error project (red badge)
6. Killed project (gray badge)
7. Start dialog (empty)
8. Start dialog (filled)
9. Logs modal
10. Error message
11. Loading state

## Success Criteria Checklist

- [ ] All manual tests pass
- [ ] No console errors
- [ ] All acceptance criteria met
- [ ] Cross-browser compatible
- [ ] Keyboard accessible
- [ ] Screen reader compatible
- [ ] Performance benchmarks met
- [ ] Error handling works
- [ ] Auto-refresh stable
- [ ] Ready for Terry's automated tests

## Next Steps

1. **Manual Testing:** Complete all scenarios above
2. **Screenshot Capture:** Take screenshots for documentation
3. **Bug Fixes:** Address any issues found
4. **Terry:** Create Puppeteer automated tests
5. **Tony:** Perform comprehensive QA testing
6. **Colin:** Security review
7. **Cowboy:** Final build verification

---

**Testing completed by:** _________________
**Date:** _________________
**Issues found:** _________________
**Status:** [ ] Pass [ ] Fail [ ] Needs work
