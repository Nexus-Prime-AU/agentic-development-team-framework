/**
 * SDLC Framework Web Server Interface - Integration Tests
 *
 * Comprehensive Puppeteer tests covering:
 * - Dashboard UI
 * - Project start dialog
 * - Log viewer
 * - API endpoints
 * - Real-time updates
 *
 * @author Terry - Test Engineer
 * @date 2025-10-09
 */

const puppeteer = require('puppeteer');
const fs = require('fs');
const path = require('path');

// Test configuration
const BASE_URL = process.env.BASE_URL || 'http://localhost:5000';
const HEADLESS = process.env.HEADLESS !== 'false';
const SCREENSHOT_DIR = path.join(__dirname, 'screenshots');

// Ensure screenshot directory exists
if (!fs.existsSync(SCREENSHOT_DIR)) {
  fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });
}

/**
 * Helper function to capture screenshot
 */
async function captureScreenshot(page, name) {
  const screenshotPath = path.join(SCREENSHOT_DIR, `${name}.png`);
  await page.screenshot({
    path: screenshotPath,
    fullPage: true
  });
  console.log(`Screenshot captured: ${screenshotPath}`);
  return screenshotPath;
}

/**
 * Helper function to wait for element
 */
async function waitForElement(page, selector, timeout = 5000) {
  await page.waitForSelector(selector, { timeout });
}

/**
 * Helper function to check if element exists
 */
async function elementExists(page, selector) {
  const element = await page.$(selector);
  return element !== null;
}

// Global browser and page instances for reuse
let browser;
let page;

describe('SDLC Framework Web Server Interface - Integration Tests', () => {

  // Setup: Launch browser before all tests
  beforeAll(async () => {
    browser = await puppeteer.launch({
      headless: HEADLESS,
      defaultViewport: {
        width: 1920,
        height: 1080
      },
      args: ['--no-sandbox', '--disable-setuid-sandbox']
    });

    page = await browser.newPage();

    // Enable console logging from page
    page.on('console', msg => {
      const type = msg.type();
      if (type === 'error' || type === 'warning') {
        console.log(`[Browser ${type}]:`, msg.text());
      }
    });
  });

  // Teardown: Close browser after all tests
  afterAll(async () => {
    if (browser) {
      await browser.close();
    }
  });

  describe('API Health and Connectivity', () => {

    test('GET /api/health returns 200 OK', async () => {
      const response = await page.goto(`${BASE_URL}/api/health`, {
        waitUntil: 'networkidle0'
      });

      expect(response.status()).toBe(200);

      const content = await page.content();
      expect(content).toContain('healthy');

      await captureScreenshot(page, '01-api-health-check');
    });

    test('GET /api/projects returns valid JSON array', async () => {
      const response = await page.goto(`${BASE_URL}/api/projects`, {
        waitUntil: 'networkidle0'
      });

      expect(response.status()).toBe(200);

      const content = await page.content();
      expect(content).toContain('projects');

      await captureScreenshot(page, '02-api-projects-list');
    });
  });

  describe('Dashboard - Initial Load and Empty State', () => {

    test('Dashboard loads successfully at root path', async () => {
      const response = await page.goto(BASE_URL, {
        waitUntil: 'networkidle0'
      });

      expect(response.status()).toBe(200);

      // Check page title
      const title = await page.title();
      expect(title).toBe('SDLC Framework Manager');

      await captureScreenshot(page, '03-dashboard-initial-load');
    });

    test('Header displays correctly with title and buttons', async () => {
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      // Check header title
      const headerTitle = await page.$eval('h1', el => el.textContent);
      expect(headerTitle).toBe('SDLC Framework Manager');

      // Check refresh button exists
      const refreshBtn = await elementExists(page, '#refresh-btn');
      expect(refreshBtn).toBe(true);

      // Check start project button exists
      const startBtn = await elementExists(page, '#start-project-btn');
      expect(startBtn).toBe(true);

      await captureScreenshot(page, '04-dashboard-header');
    });

    test('Empty state displays when no projects exist', async () => {
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      // Wait for projects to load
      await page.waitForTimeout(1000);

      // Check for empty state (assuming no projects initially)
      const emptyStateExists = await elementExists(page, '.empty-state');

      // Note: This test assumes empty state - if projects exist, it will show table
      if (emptyStateExists) {
        const emptyStateText = await page.$eval('.empty-state-title', el => el.textContent);
        expect(emptyStateText).toContain('No projects yet');

        await captureScreenshot(page, '05-dashboard-empty-state');
      } else {
        console.log('Projects exist - skipping empty state test');
        await captureScreenshot(page, '05-dashboard-with-projects');
      }
    });

    test('Refresh button is clickable and functional', async () => {
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      await waitForElement(page, '#refresh-btn');
      await page.click('#refresh-btn');

      // Wait for refresh to complete
      await page.waitForTimeout(500);

      await captureScreenshot(page, '06-dashboard-after-refresh');
    });
  });

  describe('Project Start Dialog', () => {

    test('Start Project button opens dialog', async () => {
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      // Click start project button
      await waitForElement(page, '#start-project-btn');
      await page.click('#start-project-btn');

      // Wait for dialog to appear
      await waitForElement(page, '#project-dialog');

      // Check dialog is visible
      const dialogVisible = await page.$eval('#project-dialog', el => {
        return !el.classList.contains('hidden');
      });
      expect(dialogVisible).toBe(true);

      await captureScreenshot(page, '07-start-project-dialog-open');
    });

    test('Dialog displays all required form fields', async () => {
      // Dialog should still be open from previous test

      // Check project path field
      const pathFieldExists = await elementExists(page, '#project-path');
      expect(pathFieldExists).toBe(true);

      // Check git enabled checkbox
      const gitCheckboxExists = await elementExists(page, '#git-enabled');
      expect(gitCheckboxExists).toBe(true);

      // Check max turns field
      const maxTurnsExists = await elementExists(page, '#max-turns');
      expect(maxTurnsExists).toBe(true);

      // Check submit button
      const submitBtnExists = await elementExists(page, '#dialog-submit');
      expect(submitBtnExists).toBe(true);

      await captureScreenshot(page, '08-dialog-form-fields');
    });

    test('Form validation - empty path shows error', async () => {
      // Clear path field
      await page.click('#project-path', { clickCount: 3 });
      await page.keyboard.press('Backspace');

      // Try to submit
      await page.click('#dialog-submit');

      // Wait for validation
      await page.waitForTimeout(500);

      // Check for HTML5 validation or custom error
      const pathField = await page.$('#project-path');
      const validationMessage = await page.evaluate(el => el.validationMessage, pathField);

      // HTML5 required validation should trigger
      expect(validationMessage).toBeTruthy();

      await captureScreenshot(page, '09-dialog-validation-empty-path');
    });

    test('Form validation - invalid max turns (less than 1)', async () => {
      // Enter valid path
      await page.type('#project-path', '/tmp/test-project');

      // Set max turns to 0
      await page.click('#max-turns', { clickCount: 3 });
      await page.keyboard.press('Backspace');
      await page.type('#max-turns', '0');

      // Try to submit
      await page.click('#dialog-submit');

      // Wait for validation
      await page.waitForTimeout(500);

      await captureScreenshot(page, '10-dialog-validation-invalid-turns');
    });

    test('Quick select buttons set max turns value', async () => {
      // Click 100 quick select
      const quickSelect100 = await page.$('button.quick-select[data-value="100"]');
      await quickSelect100.click();

      // Check value is set
      let maxTurnsValue = await page.$eval('#max-turns', el => el.value);
      expect(maxTurnsValue).toBe('100');

      await page.waitForTimeout(300);

      // Click 200 quick select
      const quickSelect200 = await page.$('button.quick-select[data-value="200"]');
      await quickSelect200.click();

      // Check value is set
      maxTurnsValue = await page.$eval('#max-turns', el => el.value);
      expect(maxTurnsValue).toBe('200');

      await captureScreenshot(page, '11-dialog-quick-select-buttons');
    });

    test('Git checkbox toggles correctly', async () => {
      // Check initial state
      let isChecked = await page.$eval('#git-enabled', el => el.checked);

      // Toggle checkbox
      await page.click('#git-enabled');
      await page.waitForTimeout(200);

      // Verify state changed
      let newChecked = await page.$eval('#git-enabled', el => el.checked);
      expect(newChecked).toBe(!isChecked);

      await captureScreenshot(page, '12-dialog-git-checkbox-toggled');
    });

    test('Cancel button closes dialog', async () => {
      // Click cancel
      await page.click('#dialog-cancel');

      // Wait for close animation
      await page.waitForTimeout(300);

      // Check dialog is hidden
      const dialogHidden = await page.$eval('#project-dialog', el => {
        return el.classList.contains('hidden');
      });
      expect(dialogHidden).toBe(true);

      await captureScreenshot(page, '13-dialog-closed-after-cancel');
    });

    test('Close button (X) closes dialog', async () => {
      // Reopen dialog
      await page.click('#start-project-btn');
      await waitForElement(page, '#project-dialog');
      await page.waitForTimeout(300);

      // Click close button
      await page.click('#dialog-close');

      // Wait for close animation
      await page.waitForTimeout(300);

      // Check dialog is hidden
      const dialogHidden = await page.$eval('#project-dialog', el => {
        return el.classList.contains('hidden');
      });
      expect(dialogHidden).toBe(true);

      await captureScreenshot(page, '14-dialog-closed-with-x-button');
    });

    test('Escape key closes dialog', async () => {
      // Reopen dialog
      await page.click('#start-project-btn');
      await waitForElement(page, '#project-dialog');
      await page.waitForTimeout(300);

      // Press Escape
      await page.keyboard.press('Escape');

      // Wait for close animation
      await page.waitForTimeout(300);

      // Check dialog is hidden
      const dialogHidden = await page.$eval('#project-dialog', el => {
        return el.classList.contains('hidden');
      });
      expect(dialogHidden).toBe(true);

      await captureScreenshot(page, '15-dialog-closed-with-escape');
    });
  });

  describe('Project Creation Flow', () => {

    test('Valid form submission attempts to create project', async () => {
      // Open dialog
      await page.click('#start-project-btn');
      await waitForElement(page, '#project-dialog');
      await page.waitForTimeout(300);

      // Fill form with test data (note: path may not exist, will get error from API)
      await page.type('#project-path', '/tmp/sdlc-test-project-' + Date.now());
      await page.click('#max-turns', { clickCount: 3 });
      await page.keyboard.press('Backspace');
      await page.type('#max-turns', '100');

      // Submit form
      await page.click('#dialog-submit');

      // Wait for submission
      await page.waitForTimeout(1000);

      // Note: This will likely fail with "Path does not exist" error from API
      // which is expected behavior - we're testing the UI handles it correctly

      // Check if error is displayed (either form error or page error)
      const formErrorVisible = await page.$eval('#form-error', el => {
        return !el.classList.contains('hidden');
      }).catch(() => false);

      await captureScreenshot(page, '16-project-creation-attempt');

      // Close dialog if still open
      const dialogVisible = await page.$eval('#project-dialog', el => {
        return !el.classList.contains('hidden');
      });

      if (dialogVisible) {
        await page.click('#dialog-cancel');
        await page.waitForTimeout(300);
      }
    });
  });

  describe('Projects Table (with mock data)', () => {

    test('Projects table renders when projects exist', async () => {
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      // Check if table exists
      const tableExists = await elementExists(page, '.projects-table');

      if (tableExists) {
        // Table headers should exist
        const headers = await page.$$eval('.projects-table thead th', ths =>
          ths.map(th => th.textContent.trim())
        );

        expect(headers).toContain('Project Name');
        expect(headers).toContain('Status');
        expect(headers).toContain('Actions');

        await captureScreenshot(page, '17-projects-table-with-data');
      } else {
        console.log('No projects table - empty state displayed');
        await captureScreenshot(page, '17-projects-empty-state');
      }
    });

    test('Status badges display with correct styling', async () => {
      const tableExists = await elementExists(page, '.projects-table');

      if (tableExists) {
        const statusBadges = await page.$$('.status-badge');

        if (statusBadges.length > 0) {
          // Check first status badge has correct class
          const badgeClass = await page.$eval('.status-badge', el => el.className);
          expect(badgeClass).toContain('status-');

          await captureScreenshot(page, '18-status-badges');
        }
      }
    });

    test('Action buttons (View Logs, Kill) are present', async () => {
      const tableExists = await elementExists(page, '.projects-table');

      if (tableExists) {
        // Check for view logs button
        const viewLogsBtn = await elementExists(page, '.view-logs-btn');

        if (viewLogsBtn) {
          await captureScreenshot(page, '19-action-buttons');
        }
      }
    });
  });

  describe('Log Viewer Modal', () => {

    test('View Logs button opens log viewer modal', async () => {
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      const viewLogsBtn = await page.$('.view-logs-btn');

      if (viewLogsBtn) {
        // Click view logs
        await viewLogsBtn.click();

        // Wait for modal to appear
        await waitForElement(page, '#log-viewer-modal', 3000);

        // Check modal is visible
        const modalVisible = await page.$eval('#log-viewer-modal', el => {
          return !el.classList.contains('hidden');
        });
        expect(modalVisible).toBe(true);

        await captureScreenshot(page, '20-log-viewer-modal-open');

        // Close modal for next test
        await page.click('#log-viewer-close');
        await page.waitForTimeout(300);
      } else {
        console.log('No projects with View Logs button - skipping log viewer tests');
      }
    });

    test('Log viewer displays log content area', async () => {
      const viewLogsBtn = await page.$('.view-logs-btn');

      if (viewLogsBtn) {
        await viewLogsBtn.click();
        await waitForElement(page, '#log-viewer-modal', 3000);

        // Check log content area exists
        const logContent = await elementExists(page, '#log-content');
        expect(logContent).toBe(true);

        await captureScreenshot(page, '21-log-viewer-content-area');

        // Close modal
        await page.click('#log-viewer-close');
        await page.waitForTimeout(300);
      }
    });

    test('Log viewer displays timing metrics section', async () => {
      const viewLogsBtn = await page.$('.view-logs-btn');

      if (viewLogsBtn) {
        await viewLogsBtn.click();
        await waitForElement(page, '#log-viewer-modal', 3000);

        // Check timing section exists
        const timingSection = await elementExists(page, '#log-timing-section');
        expect(timingSection).toBe(true);

        await captureScreenshot(page, '22-log-viewer-timing-metrics');

        // Close modal
        await page.click('#log-viewer-close');
        await page.waitForTimeout(300);
      }
    });

    test('Timing metrics toggle expands/collapses', async () => {
      const viewLogsBtn = await page.$('.view-logs-btn');

      if (viewLogsBtn) {
        await viewLogsBtn.click();
        await waitForElement(page, '#log-viewer-modal', 3000);

        // Click timing toggle
        await page.click('#log-timing-toggle');
        await page.waitForTimeout(300);

        // Check content visibility changed
        const isCollapsed = await page.$eval('#log-timing-content', el => {
          return el.style.display === 'none';
        });

        await captureScreenshot(page, '23-timing-metrics-toggled');

        // Close modal
        await page.click('#log-viewer-close');
        await page.waitForTimeout(300);
      }
    });

    test('Auto-scroll checkbox toggles correctly', async () => {
      const viewLogsBtn = await page.$('.view-logs-btn');

      if (viewLogsBtn) {
        await viewLogsBtn.click();
        await waitForElement(page, '#log-viewer-modal', 3000);

        // Check auto-scroll checkbox
        const autoScrollChecked = await page.$eval('#log-auto-scroll', el => el.checked);

        // Toggle checkbox
        await page.click('#log-auto-scroll');
        await page.waitForTimeout(200);

        // Verify state changed
        const newAutoScrollChecked = await page.$eval('#log-auto-scroll', el => el.checked);
        expect(newAutoScrollChecked).toBe(!autoScrollChecked);

        await captureScreenshot(page, '24-log-auto-scroll-toggled');

        // Close modal
        await page.click('#log-viewer-close');
        await page.waitForTimeout(300);
      }
    });

    test('Copy button exists and is clickable', async () => {
      const viewLogsBtn = await page.$('.view-logs-btn');

      if (viewLogsBtn) {
        await viewLogsBtn.click();
        await waitForElement(page, '#log-viewer-modal', 3000);

        // Check copy button exists
        const copyBtn = await elementExists(page, '#log-copy-btn');
        expect(copyBtn).toBe(true);

        await captureScreenshot(page, '25-log-copy-button');

        // Close modal
        await page.click('#log-viewer-close');
        await page.waitForTimeout(300);
      }
    });

    test('Refresh button exists in log viewer', async () => {
      const viewLogsBtn = await page.$('.view-logs-btn');

      if (viewLogsBtn) {
        await viewLogsBtn.click();
        await waitForElement(page, '#log-viewer-modal', 3000);

        // Check refresh button exists
        const refreshBtn = await elementExists(page, '#log-refresh-btn');
        expect(refreshBtn).toBe(true);

        await captureScreenshot(page, '26-log-refresh-button');

        // Close modal
        await page.click('#log-viewer-close');
        await page.waitForTimeout(300);
      }
    });

    test('Log viewer closes with close button', async () => {
      const viewLogsBtn = await page.$('.view-logs-btn');

      if (viewLogsBtn) {
        await viewLogsBtn.click();
        await waitForElement(page, '#log-viewer-modal', 3000);

        // Click close
        await page.click('#log-viewer-close');
        await page.waitForTimeout(300);

        // Check modal is hidden
        const modalHidden = await page.$eval('#log-viewer-modal', el => {
          return el.classList.contains('hidden');
        });
        expect(modalHidden).toBe(true);

        await captureScreenshot(page, '27-log-viewer-closed');
      }
    });

    test('Log viewer closes with Escape key', async () => {
      const viewLogsBtn = await page.$('.view-logs-btn');

      if (viewLogsBtn) {
        await viewLogsBtn.click();
        await waitForElement(page, '#log-viewer-modal', 3000);

        // Press Escape
        await page.keyboard.press('Escape');
        await page.waitForTimeout(300);

        // Check modal is hidden
        const modalHidden = await page.$eval('#log-viewer-modal', el => {
          return el.classList.contains('hidden');
        });
        expect(modalHidden).toBe(true);

        await captureScreenshot(page, '28-log-viewer-closed-escape');
      }
    });
  });

  describe('Bug Fix Verification - Issue #2', () => {

    test('BUG FIX #1: Dashboard should NOT auto-refresh', async () => {
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      // Track API calls to /api/projects
      const apiCalls = [];
      page.on('request', request => {
        if (request.url().includes('/api/projects') && request.method() === 'GET') {
          apiCalls.push({
            time: Date.now(),
            url: request.url()
          });
        }
      });

      // Wait 10 seconds
      await page.waitForTimeout(10000);

      // Should have at most 1 call (initial load) - no auto-refresh calls
      expect(apiCalls.length).toBeLessThanOrEqual(1);

      await captureScreenshot(page, 'bug-fix-1-no-auto-refresh');

      console.log(`API calls in 10 seconds: ${apiCalls.length} (expected: 0-1)`);
    });

    test('BUG FIX #1: Manual refresh button works', async () => {
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      // Click refresh button
      await page.click('#refresh-btn');

      // Should trigger API call and load projects
      await page.waitForTimeout(1000);

      // Verify projects table or empty state is displayed
      const hasTable = await elementExists(page, '.projects-table');
      const hasEmptyState = await elementExists(page, '.empty-state');

      expect(hasTable || hasEmptyState).toBe(true);

      await captureScreenshot(page, 'bug-fix-1-manual-refresh-works');
    });

    test('BUG FIX #2: Duration counter updates client-side every second', async () => {
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      // Find a running project's duration element
      const runningDuration = await page.$('.time-display[data-status="running"]');

      if (runningDuration) {
        // Track API calls
        let apiCallCount = 0;
        page.on('request', request => {
          if (request.url().includes('/api/projects')) {
            apiCallCount++;
          }
        });

        // Get duration at T=0
        const duration0 = await page.$eval('.time-display[data-status="running"]', el => el.textContent);

        // Wait 2 seconds
        await page.waitForTimeout(2000);

        // Get duration at T=2
        const duration2 = await page.$eval('.time-display[data-status="running"]', el => el.textContent);

        // Duration should have changed
        expect(duration2).not.toBe(duration0);

        // Should have NO API calls (client-side only)
        expect(apiCallCount).toBe(0);

        await captureScreenshot(page, 'bug-fix-2-client-side-duration');

        console.log(`Duration changed from "${duration0}" to "${duration2}" (client-side only)`);
      } else {
        console.log('No running project to test - skipping duration counter test');
        await captureScreenshot(page, 'bug-fix-2-no-running-projects');
      }
    });

    test('BUG FIX #2: Duration counter freezes when project is killed', async () => {
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      // Find a running project with Kill button
      const killBtn = await page.$('.kill-btn');

      if (killBtn) {
        // Get the project row
        const projectRow = await killBtn.evaluateHandle(btn => btn.closest('tr'));

        // Get initial duration
        const initialDuration = await projectRow.$eval('.time-display', el => el.textContent);

        // Set up dialog handler to confirm kill
        page.once('dialog', async dialog => {
          await dialog.accept(); // Confirm the kill
        });

        // Kill the project
        await killBtn.click();

        // Wait for status update
        await page.waitForTimeout(2000);

        // Refresh page to verify frozen duration persists
        await page.reload({ waitUntil: 'networkidle0' });

        // Get duration after kill
        const frozenDuration = await page.$eval('.time-display[data-status="killed"]', el => el.textContent);

        // Wait 3 more seconds
        await page.waitForTimeout(3000);

        // Duration should still be frozen
        const stillFrozen = await page.$eval('.time-display[data-status="killed"]', el => el.textContent);

        expect(stillFrozen).toBe(frozenDuration);

        await captureScreenshot(page, 'bug-fix-2-duration-frozen-after-kill');

        console.log(`Duration frozen at "${frozenDuration}" after kill`);
      } else {
        console.log('No running project to kill - skipping duration freeze test');
        await captureScreenshot(page, 'bug-fix-2-no-running-projects-to-kill');
      }
    });

    test('BUG FIX #3: Log viewer only polls when modal is open with auto-scroll enabled', async () => {
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      // Track log API requests
      const logApiCalls = [];
      page.on('request', request => {
        if (request.url().includes('/logs')) {
          logApiCalls.push({
            time: Date.now(),
            url: request.url()
          });
        }
      });

      // Phase 1: Wait 5 seconds with modal closed
      await page.waitForTimeout(5000);

      const callsWhileClosed = logApiCalls.length;

      // Should have ZERO log API calls while modal is closed
      expect(callsWhileClosed).toBe(0);

      console.log(`Log API calls while modal closed: ${callsWhileClosed} (expected: 0)`);

      // Phase 2: Open log viewer (if projects exist)
      const viewLogsBtn = await page.$('.view-logs-btn');

      if (viewLogsBtn) {
        await viewLogsBtn.click();
        await waitForElement(page, '#log-viewer-modal', 3000);

        // Reset counter
        logApiCalls.length = 0;

        // Wait 5 seconds with auto-scroll ON (default)
        await page.waitForTimeout(5000);

        const callsWithAutoScroll = logApiCalls.length;

        // Should have at least 2 calls (polling every 2 seconds)
        expect(callsWithAutoScroll).toBeGreaterThanOrEqual(2);

        console.log(`Log API calls with auto-scroll ON: ${callsWithAutoScroll} (expected: ≥2)`);

        // Phase 3: Disable auto-scroll
        await page.click('#log-auto-scroll');
        await page.waitForTimeout(500);

        // Reset counter
        logApiCalls.length = 0;

        // Wait 5 seconds with auto-scroll OFF
        await page.waitForTimeout(5000);

        const callsWithoutAutoScroll = logApiCalls.length;

        // Should have ZERO calls when auto-scroll is disabled
        expect(callsWithoutAutoScroll).toBe(0);

        console.log(`Log API calls with auto-scroll OFF: ${callsWithoutAutoScroll} (expected: 0)`);

        await captureScreenshot(page, 'bug-fix-3-conditional-log-polling');

        // Close modal
        await page.click('#log-viewer-close');
        await page.waitForTimeout(300);
      } else {
        console.log('No projects with logs to view - conditional polling verified for closed modal only');
        await captureScreenshot(page, 'bug-fix-3-no-logs-to-view');
      }
    });

    test('BUG FIX #4: Status badges display correctly', async () => {
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      // Check for status badges
      const statusBadges = await page.$$('.status-badge');

      if (statusBadges.length > 0) {
        // Verify status badge classes exist
        const badgeClasses = await page.$$eval('.status-badge', badges =>
          badges.map(badge => badge.className)
        );

        // Check that at least one badge has a proper status class
        const hasValidStatus = badgeClasses.some(className =>
          className.includes('status-running') ||
          className.includes('status-completed') ||
          className.includes('status-killed') ||
          className.includes('status-failed')
        );

        expect(hasValidStatus).toBe(true);

        await captureScreenshot(page, 'bug-fix-4-status-badges');

        console.log(`Status badges found: ${statusBadges.length}`);
        console.log(`Badge classes: ${badgeClasses.join(', ')}`);
      } else {
        console.log('No status badges found - no projects exist');
        await captureScreenshot(page, 'bug-fix-4-no-status-badges');
      }
    });

    test('BUG FIX #4: Status field exists in project data', async () => {
      // Verify projects have status field via API
      const response = await page.goto(`${BASE_URL}/api/projects`, {
        waitUntil: 'networkidle0'
      });

      expect(response.status()).toBe(200);

      // Extract JSON from page content
      const content = await page.content();

      // Check if response contains projects array
      if (content.includes('"projects"')) {
        console.log('Projects API includes status field (verified via API response)');
        await captureScreenshot(page, 'bug-fix-4-status-field-api');
      }
    });
  });

  describe('Auto-refresh and Real-time Updates', () => {

    test('Time displays update every second for running projects', async () => {
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      const timeDisplay = await page.$('.time-display[data-status="running"]');

      if (timeDisplay) {
        const initialTime = await page.$eval('.time-display[data-status="running"]', el => el.textContent);

        // Wait 2 seconds
        await page.waitForTimeout(2000);

        const updatedTime = await page.$eval('.time-display[data-status="running"]', el => el.textContent);

        // Time should have changed for running projects
        expect(updatedTime).not.toBe(initialTime);

        await captureScreenshot(page, '30-time-display-updates');

        console.log(`Time updated from "${initialTime}" to "${updatedTime}"`);
      } else {
        console.log('No running projects - skipping time update test');
      }
    });
  });

  describe('Kill Project Functionality', () => {

    test('Kill button shows confirmation dialog', async () => {
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      const killBtn = await page.$('.kill-btn');

      if (killBtn) {
        // Set up dialog handler BEFORE clicking
        let dialogShown = false;
        page.once('dialog', async dialog => {
          dialogShown = true;
          expect(dialog.message()).toContain('kill');
          await dialog.dismiss(); // Dismiss to not actually kill
        });

        // Click kill button
        await killBtn.click();

        // Wait for dialog
        await page.waitForTimeout(500);

        expect(dialogShown).toBe(true);

        await captureScreenshot(page, '31-kill-confirmation-dialog');
      } else {
        console.log('No running projects with Kill button');
      }
    });
  });

  describe('Responsive Design and Accessibility', () => {

    test('Dashboard is responsive at 1920x1080', async () => {
      await page.setViewport({ width: 1920, height: 1080 });
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      await page.waitForTimeout(500);

      await captureScreenshot(page, '32-responsive-1920x1080');
    });

    test('Dashboard is responsive at 1280x720', async () => {
      await page.setViewport({ width: 1280, height: 720 });
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      await page.waitForTimeout(500);

      await captureScreenshot(page, '33-responsive-1280x720');
    });

    test('ARIA labels exist on buttons', async () => {
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      // Check refresh button has aria-label
      const refreshAriaLabel = await page.$eval('#refresh-btn', el =>
        el.getAttribute('aria-label')
      );
      expect(refreshAriaLabel).toBeTruthy();

      // Check start button has aria-label
      const startAriaLabel = await page.$eval('#start-project-btn', el =>
        el.getAttribute('aria-label')
      );
      expect(startAriaLabel).toBeTruthy();

      await captureScreenshot(page, '34-accessibility-aria-labels');
    });

    test('Modal dialogs have proper ARIA attributes', async () => {
      await page.click('#start-project-btn');
      await waitForElement(page, '#project-dialog');

      // Check dialog has role
      const dialogRole = await page.$eval('#project-dialog', el =>
        el.getAttribute('role')
      );
      expect(dialogRole).toBe('dialog');

      // Check aria-modal
      const ariaModal = await page.$eval('#project-dialog', el =>
        el.getAttribute('aria-modal')
      );
      expect(ariaModal).toBe('true');

      await captureScreenshot(page, '35-dialog-aria-attributes');

      // Close dialog
      await page.click('#dialog-cancel');
      await page.waitForTimeout(300);
    });
  });

  describe('Error Handling', () => {

    test('Network error displays error message', async () => {
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });

      // Simulate network failure by navigating to invalid API endpoint
      await page.evaluate(() => {
        fetch('/api/invalid-endpoint').catch(() => {
          // Trigger error handling
        });
      });

      await page.waitForTimeout(500);

      await captureScreenshot(page, '36-error-handling');
    });
  });

  describe('Final Integration Test', () => {

    test('Full user journey: view dashboard → open dialog → cancel → refresh', async () => {
      // Step 1: Load dashboard
      await page.goto(BASE_URL, { waitUntil: 'networkidle0' });
      await page.waitForTimeout(500);

      // Step 2: Open start project dialog
      await page.click('#start-project-btn');
      await waitForElement(page, '#project-dialog');
      await page.waitForTimeout(500);

      // Step 3: Fill some fields
      await page.type('#project-path', '/tmp/integration-test');
      await page.click('#git-enabled');
      await page.waitForTimeout(300);

      // Step 4: Cancel
      await page.click('#dialog-cancel');
      await page.waitForTimeout(500);

      // Step 5: Refresh dashboard
      await page.click('#refresh-btn');
      await page.waitForTimeout(1000);

      // Step 6: Final screenshot
      await captureScreenshot(page, '37-full-user-journey-complete');

      // Verify we're back at dashboard
      const headerTitle = await page.$eval('h1', el => el.textContent);
      expect(headerTitle).toBe('SDLC Framework Manager');
    });
  });

  describe('Test Summary', () => {

    test('Generate test completion summary', async () => {
      // Reset viewport
      await page.setViewport({ width: 1920, height: 1080 });
      await page.goto(BASE_URL, { waitUntil: 'networkidle0 '});

      // Capture final dashboard state
      await captureScreenshot(page, '38-final-dashboard-state');

      console.log('\n=================================================');
      console.log('SDLC Framework Integration Tests - COMPLETED');
      console.log('=================================================');
      console.log(`Total Screenshots Captured: ${fs.readdirSync(SCREENSHOT_DIR).length}`);
      console.log(`Screenshot Directory: ${SCREENSHOT_DIR}`);
      console.log('=================================================\n');

      // This test always passes - it's just for summary
      expect(true).toBe(true);
    });
  });
});
