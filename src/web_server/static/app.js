/**
 * SDLC Framework Manager - Main Application
 * Handles dashboard rendering, auto-refresh, and project management
 */

class Dashboard {
    constructor() {
        this.projects = [];
        this.autoRefreshInterval = null;
        this.timeUpdateInterval = null;
        this.isLoading = false;
        this.filter = 'all';
        this.sortBy = 'created_at';
        this.sortDesc = true;
    }

    /**
     * Initialize the dashboard
     */
    async init() {
        await this.loadProjects();
        this.render();
        this.startAutoRefresh();
        this.startTimeUpdates();
        this.attachEventListeners();
    }

    /**
     * Attach event listeners to UI elements
     */
    attachEventListeners() {
        // Refresh button
        const refreshBtn = document.getElementById('refresh-btn');
        if (refreshBtn) {
            refreshBtn.addEventListener('click', () => this.refresh());
        }

        // Start project button
        const startBtn = document.getElementById('start-project-btn');
        if (startBtn) {
            startBtn.addEventListener('click', () => dialog.open());
        }
    }

    /**
     * Load projects from API
     */
    async loadProjects() {
        try {
            this.showLoading(true);
            this.hideError();

            const response = await fetch('/api/projects');
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            const data = await response.json();
            this.projects = data.projects || [];

        } catch (error) {
            console.error('Error loading projects:', error);
            this.showError(`Failed to load projects: ${error.message}`);
        } finally {
            this.showLoading(false);
        }
    }

    /**
     * Refresh projects list
     */
    async refresh() {
        await this.loadProjects();
        this.render();
    }

    /**
     * Render the dashboard
     */
    render() {
        const container = document.getElementById('projects-container');
        if (!container) return;

        if (this.projects.length === 0) {
            container.innerHTML = this.renderEmptyState();
        } else {
            container.innerHTML = this.renderTable();
            this.attachTableEventListeners();
        }
    }

    /**
     * Render empty state
     */
    renderEmptyState() {
        return `
            <div class="empty-state">
                <svg class="empty-state-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path>
                </svg>
                <div class="empty-state-title">No projects yet</div>
                <div class="empty-state-description">
                    Click "Start New Project" to begin managing your SDLC processes
                </div>
            </div>
        `;
    }

    /**
     * Render projects table
     */
    renderTable() {
        const sortedProjects = this.getSortedProjects();

        return `
            <table class="projects-table">
                <thead>
                    <tr>
                        <th>Project Name</th>
                        <th>Path</th>
                        <th>Status</th>
                        <th>Start Time</th>
                        <th>Duration</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    ${sortedProjects.map(project => this.renderProjectRow(project)).join('')}
                </tbody>
            </table>
        `;
    }

    /**
     * Render a single project row
     */
    renderProjectRow(project) {
        const status = project.status || 'unknown';
        const statusClass = `status-${status.toLowerCase()}`;
        const statusText = status.charAt(0).toUpperCase() + status.slice(1);

        const startTime = this.formatDateTime(project.created_at);
        const duration = this.calculateDuration(project.created_at, project.updated_at);

        return `
            <tr data-project-id="${project.id}">
                <td class="font-medium text-gray-900">${this.escapeHtml(project.name)}</td>
                <td class="text-sm text-gray-600 max-w-xs truncate" title="${this.escapeHtml(project.path)}">
                    ${this.escapeHtml(project.path)}
                </td>
                <td>
                    <span class="status-badge ${statusClass}">
                        ${statusText}
                    </span>
                </td>
                <td class="text-sm text-gray-600">${startTime}</td>
                <td class="time-display" data-start="${project.created_at}">${duration}</td>
                <td>
                    <div class="flex gap-2">
                        <button
                            class="action-btn action-btn-secondary view-logs-btn"
                            data-project-id="${project.id}"
                            aria-label="View logs for ${this.escapeHtml(project.name)}">
                            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path>
                            </svg>
                            Logs
                        </button>
                        ${status === 'running' ? `
                            <button
                                class="action-btn action-btn-danger kill-btn"
                                data-project-id="${project.id}"
                                aria-label="Kill ${this.escapeHtml(project.name)}">
                                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                                </svg>
                                Kill
                            </button>
                        ` : ''}
                    </div>
                </td>
            </tr>
        `;
    }

    /**
     * Attach event listeners to table buttons
     */
    attachTableEventListeners() {
        // View logs buttons
        document.querySelectorAll('.view-logs-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const projectId = e.currentTarget.dataset.projectId;
                this.viewLogs(projectId);
            });
        });

        // Kill buttons
        document.querySelectorAll('.kill-btn').forEach(btn => {
            btn.addEventListener('click', async (e) => {
                const projectId = e.currentTarget.dataset.projectId;
                if (confirm('Are you sure you want to kill this project?')) {
                    await this.killProject(projectId);
                }
            });
        });
    }

    /**
     * View project logs
     */
    async viewLogs(projectId) {
        const project = this.projects.find(p => p.id === projectId);
        if (logViewer) {
            logViewer.open(projectId, project?.name || 'Unknown Project');
        }
    }

    /**
     * Kill a running project
     */
    async killProject(projectId) {
        try {
            const response = await fetch(`/api/projects/${projectId}`, {
                method: 'DELETE'
            });

            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            await this.refresh();

        } catch (error) {
            console.error('Error killing project:', error);
            this.showError(`Failed to kill project: ${error.message}`);
        }
    }

    /**
     * Get sorted projects
     */
    getSortedProjects() {
        return [...this.projects].sort((a, b) => {
            const aVal = a[this.sortBy] || '';
            const bVal = b[this.sortBy] || '';

            if (aVal < bVal) return this.sortDesc ? 1 : -1;
            if (aVal > bVal) return this.sortDesc ? -1 : 1;
            return 0;
        });
    }

    /**
     * Start auto-refresh interval
     */
    startAutoRefresh() {
        // Refresh every 3 seconds
        this.autoRefreshInterval = setInterval(() => {
            this.refresh();
        }, 3000);
    }

    /**
     * Start time updates interval
     */
    startTimeUpdates() {
        // Update times every second
        this.timeUpdateInterval = setInterval(() => {
            this.updateElapsedTimes();
        }, 1000);
    }

    /**
     * Update elapsed times in the UI
     */
    updateElapsedTimes() {
        document.querySelectorAll('.time-display').forEach(el => {
            const startTime = el.dataset.start;
            if (startTime) {
                const duration = this.calculateDuration(startTime);
                el.textContent = duration;
            }
        });
    }

    /**
     * Calculate duration between two timestamps
     */
    calculateDuration(startTime, endTime = null) {
        const start = new Date(startTime);
        const end = endTime ? new Date(endTime) : new Date();

        const diff = Math.floor((end - start) / 1000); // seconds

        if (diff < 60) {
            return `${diff}s`;
        } else if (diff < 3600) {
            const minutes = Math.floor(diff / 60);
            const seconds = diff % 60;
            return `${minutes}m ${seconds}s`;
        } else {
            const hours = Math.floor(diff / 3600);
            const minutes = Math.floor((diff % 3600) / 60);
            return `${hours}h ${minutes}m`;
        }
    }

    /**
     * Format date time for display
     */
    formatDateTime(timestamp) {
        if (!timestamp) return 'N/A';

        const date = new Date(timestamp);
        return date.toLocaleString();
    }

    /**
     * Show loading indicator
     */
    showLoading(show) {
        const indicator = document.getElementById('loading-indicator');
        if (indicator) {
            indicator.classList.toggle('hidden', !show);
        }
        this.isLoading = show;
    }

    /**
     * Show error message
     */
    showError(message) {
        const errorEl = document.getElementById('error-message');
        const errorText = document.getElementById('error-text');

        if (errorEl && errorText) {
            errorText.textContent = message;
            errorEl.classList.remove('hidden');

            // Auto-hide after 5 seconds
            setTimeout(() => this.hideError(), 5000);
        }
    }

    /**
     * Hide error message
     */
    hideError() {
        const errorEl = document.getElementById('error-message');
        if (errorEl) {
            errorEl.classList.add('hidden');
        }
    }

    /**
     * Escape HTML to prevent XSS
     */
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}


/**
 * Project Start Dialog
 * Handles the modal for starting new projects
 */
class ProjectStartDialog {
    constructor() {
        this.dialog = null;
        this.form = null;
        this.isSubmitting = false;
    }

    /**
     * Initialize dialog elements
     */
    init() {
        this.dialog = document.getElementById('project-dialog');
        this.form = document.getElementById('project-form');

        if (!this.dialog || !this.form) {
            console.error('Dialog elements not found');
            return;
        }

        this.attachEventListeners();
    }

    /**
     * Attach event listeners
     */
    attachEventListeners() {
        // Close button
        const closeBtn = document.getElementById('dialog-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', () => this.close());
        }

        // Cancel button
        const cancelBtn = document.getElementById('dialog-cancel');
        if (cancelBtn) {
            cancelBtn.addEventListener('click', () => this.close());
        }

        // Overlay click
        const overlay = document.getElementById('dialog-overlay');
        if (overlay) {
            overlay.addEventListener('click', () => this.close());
        }

        // Form submit
        this.form.addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleSubmit();
        });

        // Quick select buttons
        document.querySelectorAll('.quick-select').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const value = e.target.dataset.value;
                document.getElementById('max-turns').value = value;
            });
        });

        // Escape key to close
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && !this.dialog.classList.contains('hidden')) {
                this.close();
            }
        });
    }

    /**
     * Open the dialog
     */
    open() {
        if (!this.dialog) return;

        this.dialog.classList.remove('hidden');
        this.resetForm();

        // Focus first input
        const firstInput = document.getElementById('project-path');
        if (firstInput) {
            setTimeout(() => firstInput.focus(), 100);
        }
    }

    /**
     * Close the dialog
     */
    close() {
        if (!this.dialog) return;

        this.dialog.classList.add('hidden');
        this.resetForm();
    }

    /**
     * Reset the form
     */
    resetForm() {
        if (this.form) {
            this.form.reset();
            this.hideFormError();
            this.hideFieldErrors();
        }
    }

    /**
     * Handle form submission
     */
    async handleSubmit() {
        if (this.isSubmitting) return;

        this.hideFormError();
        this.hideFieldErrors();

        // Get form data
        const formData = new FormData(this.form);
        const data = {
            path: formData.get('path'),
            git_enabled: formData.get('git_enabled') === 'on',
            max_turns: parseInt(formData.get('max_turns'), 10)
        };

        // Validate
        if (!this.validate(data)) {
            return;
        }

        // Submit
        try {
            this.setSubmitting(true);

            const response = await fetch('/api/projects', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || `HTTP ${response.status}: ${response.statusText}`);
            }

            // Success - close dialog and refresh
            this.close();
            dashboard.refresh();

        } catch (error) {
            console.error('Error starting project:', error);
            this.showFormError(error.message);
        } finally {
            this.setSubmitting(false);
        }
    }

    /**
     * Validate form data
     */
    validate(data) {
        let isValid = true;

        // Validate path
        if (!data.path || data.path.trim() === '') {
            this.showFieldError('path-error', 'Project path is required');
            isValid = false;
        }

        // Validate max turns
        if (!data.max_turns || data.max_turns < 1) {
            this.showFieldError('turns-error', 'Max turns must be at least 1');
            isValid = false;
        }

        return isValid;
    }

    /**
     * Set submitting state
     */
    setSubmitting(submitting) {
        this.isSubmitting = submitting;

        const submitBtn = document.getElementById('dialog-submit');
        const submitText = document.getElementById('submit-text');
        const submitSpinner = document.getElementById('submit-spinner');

        if (submitBtn) {
            submitBtn.disabled = submitting;
        }

        if (submitText && submitSpinner) {
            if (submitting) {
                submitText.textContent = 'Starting...';
                submitSpinner.classList.remove('hidden');
            } else {
                submitText.textContent = 'Start Project';
                submitSpinner.classList.add('hidden');
            }
        }
    }

    /**
     * Show form-level error
     */
    showFormError(message) {
        const errorEl = document.getElementById('form-error');
        if (errorEl) {
            errorEl.textContent = message;
            errorEl.classList.remove('hidden');
        }
    }

    /**
     * Hide form-level error
     */
    hideFormError() {
        const errorEl = document.getElementById('form-error');
        if (errorEl) {
            errorEl.classList.add('hidden');
        }
    }

    /**
     * Show field-level error
     */
    showFieldError(fieldId, message) {
        const errorEl = document.getElementById(fieldId);
        if (errorEl) {
            errorEl.textContent = message;
            errorEl.classList.remove('hidden');
        }
    }

    /**
     * Hide all field errors
     */
    hideFieldErrors() {
        ['path-error', 'turns-error'].forEach(id => {
            const errorEl = document.getElementById(id);
            if (errorEl) {
                errorEl.classList.add('hidden');
            }
        });
    }
}


/**
 * Log Viewer Modal
 * Displays project logs with real-time streaming, syntax highlighting, and timing metrics
 */
class LogViewer {
    constructor() {
        this.modal = null;
        this.projectId = null;
        this.projectName = null;
        this.pollInterval = null;
        this.autoScroll = true;
        this.rawLogs = '';
    }

    /**
     * Initialize log viewer elements
     */
    init() {
        this.modal = document.getElementById('log-viewer-modal');
        if (!this.modal) {
            console.error('Log viewer modal not found');
            return;
        }

        this.attachEventListeners();
    }

    /**
     * Attach event listeners
     */
    attachEventListeners() {
        // Close button
        const closeBtn = document.getElementById('log-viewer-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', () => this.close());
        }

        // Overlay click
        const overlay = document.getElementById('log-viewer-overlay');
        if (overlay) {
            overlay.addEventListener('click', () => this.close());
        }

        // Auto-scroll toggle
        const autoScrollToggle = document.getElementById('log-auto-scroll');
        if (autoScrollToggle) {
            autoScrollToggle.addEventListener('change', (e) => {
                this.autoScroll = e.target.checked;
            });
        }

        // Refresh button
        const refreshBtn = document.getElementById('log-refresh-btn');
        if (refreshBtn) {
            refreshBtn.addEventListener('click', () => this.loadLogs());
        }

        // Copy button
        const copyBtn = document.getElementById('log-copy-btn');
        if (copyBtn) {
            copyBtn.addEventListener('click', () => this.copyToClipboard());
        }

        // Timing toggle
        const timingToggle = document.getElementById('log-timing-toggle');
        if (timingToggle) {
            timingToggle.addEventListener('click', () => this.toggleTimingSection());
        }

        // Escape key to close
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && !this.modal.classList.contains('hidden')) {
                this.close();
            }
        });
    }

    /**
     * Open the log viewer
     */
    async open(projectId, projectName) {
        this.projectId = projectId;
        this.projectName = projectName;

        if (!this.modal) return;

        // Set project name
        const nameEl = document.getElementById('log-viewer-project-name');
        if (nameEl) {
            nameEl.textContent = projectName;
        }

        // Show modal
        this.modal.classList.remove('hidden');

        // Load logs
        await this.loadLogs();

        // Start polling for updates (every 2 seconds)
        this.startPolling();
    }

    /**
     * Close the log viewer
     */
    close() {
        if (!this.modal) return;

        this.modal.classList.add('hidden');
        this.stopPolling();
        this.projectId = null;
        this.projectName = null;
        this.rawLogs = '';
    }

    /**
     * Start polling for log updates
     */
    startPolling() {
        this.stopPolling();
        this.pollInterval = setInterval(() => {
            this.loadLogs();
        }, 2000);
    }

    /**
     * Stop polling
     */
    stopPolling() {
        if (this.pollInterval) {
            clearInterval(this.pollInterval);
            this.pollInterval = null;
        }
    }

    /**
     * Load logs from API
     */
    async loadLogs() {
        if (!this.projectId) return;

        try {
            this.setLoading(true);

            const response = await fetch(`/api/projects/${this.projectId}/logs`);
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            const data = await response.json();
            this.rawLogs = data.logs || '';

            // Render logs with syntax highlighting
            this.renderLogs(this.rawLogs);

            // Update line count
            this.updateLineCount();

            // Auto-scroll to bottom if enabled
            if (this.autoScroll) {
                this.scrollToBottom();
            }

            this.setStatus('Updated');

        } catch (error) {
            console.error('Error loading logs:', error);
            this.setStatus(`Error: ${error.message}`, true);
        } finally {
            this.setLoading(false);
        }
    }

    /**
     * Render logs with syntax highlighting
     */
    renderLogs(logs) {
        const contentEl = document.getElementById('log-content');
        if (!contentEl) return;

        // Apply syntax highlighting
        const highlighted = this.highlightLogs(logs);
        contentEl.innerHTML = highlighted;

        // Parse and display timing metrics
        this.parseAndDisplayTimingMetrics(logs);
    }

    /**
     * Highlight structured markers in logs
     */
    highlightLogs(logs) {
        if (!logs) return '';

        // Escape HTML first
        let html = this.escapeHtml(logs);

        // Highlight markers with color classes
        const markers = [
            { pattern: /\[PHASE\]/g, class: 'log-marker-phase' },
            { pattern: /\[AGENT\]/g, class: 'log-marker-agent' },
            { pattern: /\[TIMING\]/g, class: 'log-marker-timing' },
            { pattern: /\[ERROR\]/g, class: 'log-marker-error' },
            { pattern: /\[COMPLETE\]/g, class: 'log-marker-complete' },
            { pattern: /\[TURNS\]/g, class: 'log-marker-turns' },
            { pattern: /\[STATUS\]/g, class: 'log-marker-status' },
        ];

        markers.forEach(marker => {
            html = html.replace(marker.pattern, `<span class="${marker.class}">$&</span>`);
        });

        return html;
    }

    /**
     * Parse timing metrics from logs
     */
    parseAndDisplayTimingMetrics(logs) {
        if (!logs) return;

        const metrics = {
            total_elapsed: 0,
            phases: {},
            agents: {},
            turns_used: 0,
            turns_allocated: 0
        };

        const lines = logs.split('\n');

        // Extract timing data
        lines.forEach(line => {
            // Parse TIMING markers
            const timingMatch = line.match(/\[TIMING\]\s+agent=(\S+)\s+task="([^"]+)"\s+duration_ms=(\d+)/);
            if (timingMatch) {
                const agent = timingMatch[1];
                const durationMs = parseInt(timingMatch[3]);

                if (!metrics.agents[agent]) {
                    metrics.agents[agent] = { total_ms: 0, count: 0 };
                }
                metrics.agents[agent].total_ms += durationMs;
                metrics.agents[agent].count += 1;
            }

            // Parse TURNS markers
            const turnsMatch = line.match(/\[TURNS\]\s+used=(\d+)\s+allocated=(\d+)/);
            if (turnsMatch) {
                metrics.turns_used = parseInt(turnsMatch[1]);
                metrics.turns_allocated = parseInt(turnsMatch[2]);
            }

            // Parse PHASE markers
            const phaseMatch = line.match(/\[PHASE\]\s+(.+)/);
            if (phaseMatch) {
                const phase = phaseMatch[1].trim();
                if (!metrics.phases[phase]) {
                    metrics.phases[phase] = { count: 0 };
                }
                metrics.phases[phase].count += 1;
            }
        });

        // Calculate total elapsed
        metrics.total_elapsed = Object.values(metrics.agents).reduce((sum, agent) => sum + agent.total_ms, 0);

        // Render timing metrics
        this.renderTimingMetrics(metrics);
    }

    /**
     * Render timing metrics display
     */
    renderTimingMetrics(metrics) {
        const container = document.getElementById('log-timing-data');
        if (!container) return;

        let html = '';

        // Total elapsed time card
        html += `
            <div class="timing-card">
                <div class="timing-card-header">
                    <div class="timing-card-icon" style="background-color: #DBEAFE; color: #1E40AF;">
                        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                        </svg>
                    </div>
                    <div class="timing-card-title">Total Time</div>
                </div>
                <div class="timing-card-value">${this.formatDuration(metrics.total_elapsed)}</div>
            </div>
        `;

        // Turn usage card
        const turnPercentage = metrics.turns_allocated > 0
            ? Math.round((metrics.turns_used / metrics.turns_allocated) * 100)
            : 0;
        html += `
            <div class="timing-card">
                <div class="timing-card-header">
                    <div class="timing-card-icon" style="background-color: #FED7AA; color: #C2410C;">
                        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"></path>
                        </svg>
                    </div>
                    <div class="timing-card-title">Turns Used</div>
                </div>
                <div class="timing-card-value">${metrics.turns_used} / ${metrics.turns_allocated}</div>
                <div class="timing-progress-bar">
                    <div class="timing-progress-fill" style="width: ${turnPercentage}%"></div>
                </div>
            </div>
        `;

        // Agent breakdown card
        const agentCount = Object.keys(metrics.agents).length;
        html += `
            <div class="timing-card">
                <div class="timing-card-header">
                    <div class="timing-card-icon" style="background-color: #D1FAE5; color: #065F46;">
                        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"></path>
                        </svg>
                    </div>
                    <div class="timing-card-title">Active Agents</div>
                </div>
                <div class="timing-card-value">${agentCount}</div>
            </div>
        `;

        // Agent timing breakdown (if we have agents)
        if (Object.keys(metrics.agents).length > 0) {
            html += `<div class="col-span-full mt-2"><div class="timing-card">`;
            html += `<div class="timing-card-title mb-3">Agent Breakdown</div>`;
            html += `<div class="space-y-2">`;

            Object.entries(metrics.agents)
                .sort((a, b) => b[1].total_ms - a[1].total_ms)
                .forEach(([agent, data]) => {
                    const percentage = metrics.total_elapsed > 0
                        ? Math.round((data.total_ms / metrics.total_elapsed) * 100)
                        : 0;
                    html += `
                        <div class="agent-timing-row">
                            <div class="flex justify-between items-center mb-1">
                                <span class="text-sm font-medium text-gray-700">${this.escapeHtml(agent)}</span>
                                <span class="text-sm text-gray-600">${this.formatDuration(data.total_ms)} (${percentage}%)</span>
                            </div>
                            <div class="timing-progress-bar">
                                <div class="timing-progress-fill" style="width: ${percentage}%; background-color: #10B981;"></div>
                            </div>
                        </div>
                    `;
                });

            html += `</div></div></div>`;
        }

        container.innerHTML = html;
    }

    /**
     * Format duration in milliseconds to human-readable format
     */
    formatDuration(ms) {
        if (ms < 1000) {
            return `${ms}ms`;
        } else if (ms < 60000) {
            const seconds = (ms / 1000).toFixed(1);
            return `${seconds}s`;
        } else if (ms < 3600000) {
            const minutes = Math.floor(ms / 60000);
            const seconds = Math.floor((ms % 60000) / 1000);
            return `${minutes}m ${seconds}s`;
        } else {
            const hours = Math.floor(ms / 3600000);
            const minutes = Math.floor((ms % 3600000) / 60000);
            return `${hours}h ${minutes}m`;
        }
    }

    /**
     * Toggle timing section visibility
     */
    toggleTimingSection() {
        const content = document.getElementById('log-timing-content');
        const chevron = document.getElementById('log-timing-chevron');
        const toggle = document.getElementById('log-timing-toggle');

        if (content && chevron && toggle) {
            const isExpanded = toggle.getAttribute('aria-expanded') === 'true';

            toggle.setAttribute('aria-expanded', !isExpanded);
            content.style.display = isExpanded ? 'none' : 'block';
            chevron.style.transform = isExpanded ? 'rotate(-90deg)' : 'rotate(0deg)';
        }
    }

    /**
     * Update line count display
     */
    updateLineCount() {
        const countEl = document.getElementById('log-line-count');
        if (countEl) {
            const lineCount = this.rawLogs.split('\n').length;
            countEl.textContent = `${lineCount.toLocaleString()} lines`;
        }
    }

    /**
     * Scroll to bottom of logs
     */
    scrollToBottom() {
        const container = document.getElementById('log-content-container');
        if (container) {
            container.scrollTop = container.scrollHeight;
        }
    }

    /**
     * Copy logs to clipboard
     */
    async copyToClipboard() {
        try {
            await navigator.clipboard.writeText(this.rawLogs);
            this.setStatus('Copied to clipboard!');
            setTimeout(() => this.setStatus('Ready'), 2000);
        } catch (error) {
            console.error('Error copying to clipboard:', error);
            this.setStatus('Failed to copy', true);
        }
    }

    /**
     * Set loading state
     */
    setLoading(loading) {
        const indicator = document.getElementById('log-status-indicator');
        if (indicator) {
            indicator.classList.toggle('hidden', !loading);
        }
    }

    /**
     * Set status text
     */
    setStatus(message, isError = false) {
        const statusEl = document.getElementById('log-status-text');
        if (statusEl) {
            statusEl.textContent = message;
            statusEl.classList.toggle('text-red-600', isError);
            statusEl.classList.toggle('text-gray-600', !isError);
        }
    }

    /**
     * Escape HTML to prevent XSS
     */
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}


// Initialize application when DOM is ready
let dashboard, dialog, logViewer;

document.addEventListener('DOMContentLoaded', () => {
    dashboard = new Dashboard();
    dialog = new ProjectStartDialog();
    logViewer = new LogViewer();

    dashboard.init();
    dialog.init();
    logViewer.init();
});
