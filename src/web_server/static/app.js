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
        this.selectedProjects = new Set(); // Track selected project IDs for deletion
    }

    /**
     * Initialize the dashboard
     */
    async init() {
        await this.loadProjects();
        this.render();
        // REMOVED: Auto-refresh (TASK-2.4 - Bug Fix)
        // this.startAutoRefresh();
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

        // Delete finished projects button
        const deleteFinishedBtn = document.getElementById('delete-finished-btn');
        if (deleteFinishedBtn) {
            deleteFinishedBtn.addEventListener('click', () => this.deleteFinishedProjects());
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

        // Update delete button state
        this.updateDeleteButton();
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
        const finishedProjects = sortedProjects.filter(p =>
            p.status === 'completed' || p.status === 'killed' || p.status === 'failed'
        );
        const hasFinished = finishedProjects.length > 0;
        const allSelected = hasFinished && finishedProjects.every(p => this.selectedProjects.has(p.id));

        return `
            <table class="projects-table">
                <thead>
                    <tr>
                        <th style="width: 40px;">
                            ${hasFinished ? `
                                <input
                                    type="checkbox"
                                    id="select-all-checkbox"
                                    class="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                                    ${allSelected ? 'checked' : ''}
                                    aria-label="Select all finished projects">
                            ` : ''}
                        </th>
                        <th>Project Name</th>
                        <th>Path</th>
                        <th>Status</th>
                        <th>Start Time</th>
                        <th>Duration / Cost</th>
                        <th>Turns</th>
                        <th>Agents</th>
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
        // SECURITY FIX (CRITICAL-001): Sanitize status for CSS class name to prevent injection
        const statusClass = `status-${this.escapeHtml(status.toLowerCase())}`;
        // SECURITY FIX (CRITICAL-001): Sanitize status text to prevent XSS
        const statusText = this.escapeHtml(status.charAt(0).toUpperCase() + status.slice(1));

        const startTime = this.formatDateTime(project.created_at);

        // Calculate duration and cost at $75/hour
        const durationAndCost = this.calculateDurationAndCost(project.created_at, project.end_time, status);

        // ISSUE #4: Display metrics (turns, agents)
        const turnsUsed = project.turns_used || 0;
        const maxTurns = project.max_turns || 100;
        const activeAgents = project.active_agents || 0;
        // active_agents can be either an int (count) or array (list of names)
        const agentCount = typeof activeAgents === 'number' ? activeAgents : activeAgents.length;

        // Check if project is finished (can be deleted)
        const isFinished = status === 'completed' || status === 'killed' || status === 'failed';
        const isSelected = this.selectedProjects.has(project.id);

        return `
            <tr data-project-id="${project.id}">
                <td class="text-center">
                    ${isFinished ? `
                        <input
                            type="checkbox"
                            class="project-checkbox w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                            data-project-id="${project.id}"
                            ${isSelected ? 'checked' : ''}
                            aria-label="Select ${this.escapeHtml(project.name)}">
                    ` : ''}
                </td>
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
                <td class="text-sm text-gray-600">
                    ${durationAndCost}
                </td>
                <td class="text-sm text-gray-600 metrics-display"
                    data-project-id="${project.id}">
                    ${turnsUsed}/${maxTurns}
                </td>
                <td class="text-sm text-gray-600 metrics-display"
                    data-project-id="${project.id}">
                    ${agentCount}
                </td>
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
                        ${isFinished ? `
                            <button
                                class="action-btn action-btn-primary rerun-btn"
                                data-project-id="${project.id}"
                                aria-label="Re-run ${this.escapeHtml(project.name)}">
                                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"></path>
                                </svg>
                                Re-run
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

        // Re-run buttons
        document.querySelectorAll('.rerun-btn').forEach(btn => {
            btn.addEventListener('click', async (e) => {
                const projectId = e.currentTarget.dataset.projectId;
                await this.rerunProject(projectId);
            });
        });

        // Select all checkbox
        const selectAllCheckbox = document.getElementById('select-all-checkbox');
        if (selectAllCheckbox) {
            selectAllCheckbox.addEventListener('change', (e) => {
                const checked = e.target.checked;
                const finishedProjects = this.projects.filter(p =>
                    p.status === 'completed' || p.status === 'killed' || p.status === 'failed'
                );

                if (checked) {
                    finishedProjects.forEach(p => this.selectedProjects.add(p.id));
                } else {
                    finishedProjects.forEach(p => this.selectedProjects.delete(p.id));
                }

                this.updateDeleteButton();
                this.render();
            });
        }

        // Individual project checkboxes
        document.querySelectorAll('.project-checkbox').forEach(checkbox => {
            checkbox.addEventListener('change', (e) => {
                const projectId = e.target.dataset.projectId;
                if (e.target.checked) {
                    this.selectedProjects.add(projectId);
                } else {
                    this.selectedProjects.delete(projectId);
                }
                this.updateDeleteButton();
                this.render();
            });
        });
    }

    /**
     * View project logs
     */
    async viewLogs(projectId) {
        const project = this.projects.find(p => p.id === projectId);
        if (logViewer) {
            logViewer.open(projectId, project?.name || 'Unknown Project', project?.status || 'unknown');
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
     * Re-run a finished project with same settings
     */
    async rerunProject(projectId) {
        try {
            const project = this.projects.find(p => p.id === projectId);
            if (!project) {
                throw new Error('Project not found');
            }

            // Create new project with same settings
            const response = await fetch('/api/projects', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    path: project.path,
                    git_enabled: project.git_enabled || false,
                    max_turns: project.max_turns || 200
                })
            });

            if (!response.ok) {
                const error = await response.json().catch(() => ({ error: 'Unknown error' }));
                throw new Error(error.error || `HTTP ${response.status}: ${response.statusText}`);
            }

            await this.refresh();

        } catch (error) {
            console.error('Error re-running project:', error);
            this.showError(`Failed to re-run project: ${error.message}`);
        }
    }

    /**
     * Delete selected projects
     */
    async deleteFinishedProjects() {
        if (this.selectedProjects.size === 0) {
            this.showError('No projects selected');
            return;
        }

        const count = this.selectedProjects.size;
        if (!confirm(`Delete ${count} selected project(s)?`)) {
            return;
        }

        try {
            // Delete selected projects sequentially to avoid race conditions
            // (parallel deletes cause file locking issues in the data store)
            const projectIds = Array.from(this.selectedProjects);

            for (const projectId of projectIds) {
                const response = await fetch(`/api/projects/${projectId}`, { method: 'DELETE' });

                if (!response.ok) {
                    const error = await response.json().catch(() => ({ error: 'Unknown error' }));
                    throw new Error(error.error || `Failed to delete project ${projectId}`);
                }
            }

            // Clear selection
            this.selectedProjects.clear();
            this.updateDeleteButton();

            await this.refresh();

        } catch (error) {
            console.error('Error deleting projects:', error);
            this.showError(`Failed to delete projects: ${error.message}`);
        }
    }

    /**
     * Update delete button text and state based on selection
     */
    updateDeleteButton() {
        const deleteBtn = document.getElementById('delete-finished-btn');
        if (!deleteBtn) return;

        const count = this.selectedProjects.size;
        const btnText = deleteBtn.querySelector('span');

        if (count === 0) {
            btnText.textContent = 'Delete Selected';
            deleteBtn.disabled = true;
            deleteBtn.classList.add('opacity-50', 'cursor-not-allowed');
        } else {
            btnText.textContent = `Delete Selected (${count})`;
            deleteBtn.disabled = false;
            deleteBtn.classList.remove('opacity-50', 'cursor-not-allowed');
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
     * REMOVED: (TASK-2.4 - Bug Fix) Auto-refresh caused unnecessary API calls
     */
    startAutoRefresh() {
        // Auto-refresh disabled - use manual refresh button instead
        // This method is kept for backward compatibility but does nothing
    }

    /**
     * Start time updates interval
     */
    startTimeUpdates() {
        // Update times every second
        this.timeUpdateInterval = setInterval(() => {
            this.updateElapsedTimes();
            this.updateMetricsForRunningProjects();
        }, 1000);
    }

    /**
     * Update metrics for running projects (ISSUE #4)
     */
    async updateMetricsForRunningProjects() {
        const runningProjects = this.projects.filter(p => p.status === 'running');

        for (const project of runningProjects) {
            try {
                const response = await fetch(`/api/projects/${project.id}`);
                if (response.ok) {
                    const data = await response.json();
                    const updatedProject = data.project;

                    // Update metrics in our local cache
                    const index = this.projects.findIndex(p => p.id === project.id);
                    if (index !== -1) {
                        this.projects[index] = updatedProject;
                    }

                    // Update UI metrics without full re-render
                    this.updateMetricsDisplay(updatedProject);
                }
            } catch (error) {
                console.debug(`Error updating metrics for project ${project.id}:`, error);
            }
        }
    }

    /**
     * Update metrics display for a specific project
     */
    updateMetricsDisplay(project) {
        const metricsElements = document.querySelectorAll(`.metrics-display[data-project-id="${project.id}"]`);

        metricsElements.forEach(el => {
            const parentCell = el.closest('td');
            if (!parentCell) return;

            const header = parentCell.cellIndex;
            const table = parentCell.closest('table');
            if (!table) return;

            const headers = Array.from(table.querySelectorAll('th'));
            const headerText = headers[header]?.textContent.trim();

            if (headerText === 'Turns') {
                el.textContent = `${project.turns_used || 0}/${project.max_turns || 100}`;
            } else if (headerText === 'Agents') {
                el.textContent = `${(project.active_agents || []).length}`;
            }
        });
    }

    /**
     * Update elapsed times in the UI
     * TASK-2.5: Only update running projects, freeze duration for non-running
     */
    updateElapsedTimes() {
        document.querySelectorAll('.time-display').forEach(el => {
            const startTime = el.dataset.start;
            const endTime = el.dataset.end;
            const status = el.dataset.status;

            if (startTime) {
                // Only update duration for running projects
                if (status === 'running') {
                    // Running: calculate from start to now
                    const duration = this.calculateDuration(startTime, null);
                    el.textContent = duration;
                } else {
                    // Non-running: frozen duration from start to end_time
                    const duration = this.calculateDuration(startTime, endTime || null);
                    el.textContent = duration;
                }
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
     * Calculate project duration and cost at $75/hour
     * Returns formatted string with both duration and cost
     */
    calculateDurationAndCost(startTime, endTime = null, status = 'running') {
        const start = new Date(startTime);
        const end = endTime ? new Date(endTime) : new Date();

        // Calculate duration in milliseconds
        const durationMs = end - start;

        // Format duration
        const seconds = Math.floor(durationMs / 1000);
        const minutes = Math.floor(seconds / 60);
        const hours = Math.floor(minutes / 60);
        const days = Math.floor(hours / 24);

        let durationStr;
        if (days > 0) {
            durationStr = `${days}d ${hours % 24}h`;
        } else if (hours > 0) {
            durationStr = `${hours}h ${minutes % 60}m`;
        } else if (minutes > 0) {
            durationStr = `${minutes}m ${seconds % 60}s`;
        } else {
            durationStr = `${seconds}s`;
        }

        // Calculate cost at $75/hour
        const durationHours = durationMs / (1000 * 60 * 60);
        const cost = durationHours * 75;

        // Return formatted string: "duration / $cost"
        return `${durationStr} / $${cost.toFixed(2)}`;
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
        this.projectStatus = 'unknown'; // Track project status for border styling
        this.pollInterval = null;
        this.countdownInterval = null;
        this.nextUpdateTime = null;
        this.autoScroll = true;
        this.rawLogs = '';
        this.isOpen = false; // TASK-2.6: Track modal state for conditional polling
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
        // TASK-2.6: Start/stop polling when auto-scroll is toggled
        const autoScrollToggle = document.getElementById('log-auto-scroll');
        if (autoScrollToggle) {
            autoScrollToggle.addEventListener('change', (e) => {
                this.autoScroll = e.target.checked;

                // Start or stop polling based on auto-scroll state
                if (this.autoScroll && this.isOpen) {
                    this.startPolling();
                } else {
                    this.stopPolling();
                }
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
     * TASK-2.6: Set isOpen flag and start polling conditionally
     */
    async open(projectId, projectName, projectStatus = 'unknown') {
        this.projectId = projectId;
        this.projectName = projectName;
        this.projectStatus = projectStatus;
        this.isOpen = true; // TASK-2.6: Track that modal is open

        if (!this.modal) return;

        // Set project name
        const nameEl = document.getElementById('log-viewer-project-name');
        if (nameEl) {
            nameEl.textContent = projectName;
        }

        // Show modal
        this.modal.classList.remove('hidden');

        // Update border based on status
        this.updateBorder();

        // Load logs - this will parse and potentially update status
        await this.loadLogs();

        // After loading logs, re-check status (logs may have updated it)
        // Parse logs to detect actual completion status
        this.parseAndDisplayTimingMetrics(this.rawLogs);

        // Update border again after parsing logs
        this.updateBorder();

        // ISSUE #5: Only start polling if status is still 'running' after log parse
        const isRunning = this.projectStatus === 'running';
        if (this.autoScroll && isRunning) {
            this.startPolling();
        }
    }

    /**
     * Close the log viewer
     * TASK-2.6: Clear isOpen flag and stop polling
     */
    close() {
        if (!this.modal) return;

        this.isOpen = false; // TASK-2.6: Track that modal is closed
        this.modal.classList.add('hidden');
        this.stopPolling(); // TASK-2.6: Stop polling when modal closes
        this.projectId = null;
        this.projectName = null;
        this.rawLogs = '';
    }

    /**
     * Update modal border based on project status
     * - Running: Pulsing blue border
     * - Completed: Solid green border
     * - Failed/Killed: Solid red border
     */
    updateBorder() {
        const borderEl = document.getElementById('log-status-border');
        if (!borderEl) return;

        // Remove all status classes
        borderEl.classList.remove('status-running-border', 'status-completed-border', 'status-failed-border', 'status-killed-border');

        // Add appropriate class based on status
        if (this.projectStatus === 'running') {
            borderEl.classList.add('status-running-border');
        } else if (this.projectStatus === 'completed') {
            borderEl.classList.add('status-completed-border');
        } else if (this.projectStatus === 'failed') {
            borderEl.classList.add('status-failed-border');
        } else if (this.projectStatus === 'killed') {
            borderEl.classList.add('status-killed-border');
        }
    }

    /**
     * Start polling for log updates
     * TASK-2.6: Only poll when modal is open AND auto-scroll is enabled
     */
    startPolling() {
        this.stopPolling();

        // ISSUE #5: Only poll running projects
        const isRunning = this.projectStatus === 'running';

        // TASK-2.6: Only start polling if modal is open AND auto-scroll is enabled AND project is running
        if (this.isOpen && this.autoScroll && isRunning) {
            this.pollInterval = setInterval(() => {
                this.loadLogs();
            }, 2000);

            // Start countdown timer
            this.startCountdown();
        }
    }

    /**
     * Start countdown timer showing time until next update
     */
    startCountdown() {
        this.stopCountdown();

        if (!this.isOpen || !this.autoScroll) return;

        this.nextUpdateTime = Date.now() + 2000;
        this.updateCountdown();

        this.countdownInterval = setInterval(() => {
            this.updateCountdown();
        }, 100); // Update every 100ms for smooth countdown
    }

    /**
     * Update countdown display
     */
    updateCountdown() {
        const countdownEl = document.getElementById('log-next-update');
        if (!countdownEl) return;

        if (!this.isOpen || !this.autoScroll) {
            countdownEl.classList.add('hidden');
            return;
        }

        const remaining = Math.max(0, this.nextUpdateTime - Date.now());
        const seconds = (remaining / 1000).toFixed(1);

        // ISSUE #5: Only update text if it changed to prevent flashing
        const newText = `(next update in ${seconds}s)`;
        if (countdownEl.textContent !== newText) {
            countdownEl.textContent = newText;
        }
        countdownEl.classList.remove('hidden');

        // Reset timer when it reaches zero
        if (remaining <= 0) {
            this.nextUpdateTime = Date.now() + 2000;
        }
    }

    /**
     * Stop countdown timer
     */
    stopCountdown() {
        if (this.countdownInterval) {
            clearInterval(this.countdownInterval);
            this.countdownInterval = null;
        }

        const countdownEl = document.getElementById('log-next-update');
        if (countdownEl) {
            countdownEl.classList.add('hidden');
        }
    }

    /**
     * Stop polling
     */
    stopPolling() {
        if (this.pollInterval) {
            clearInterval(this.pollInterval);
            this.pollInterval = null;
        }
        this.stopCountdown();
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

            this.setStatus('Updated');

            // Auto-scroll to bottom if enabled (use setTimeout to ensure ALL DOM updates complete)
            if (this.autoScroll) {
                // Use requestAnimationFrame for smoother scroll after DOM updates
                requestAnimationFrame(() => {
                    this.scrollToBottom();
                });
            }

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
            active_agents: new Set(),  // Track all agents that have started
            turns_used: 0,
            turns_allocated: 0
        };

        const lines = logs.split('\n');

        // Extract timing data
        lines.forEach(line => {
            // Parse AGENT markers to track agents as soon as they start
            const agentMatch = line.match(/\[AGENT\]\s+(\S+)/);
            if (agentMatch) {
                const agent = agentMatch[1];
                metrics.active_agents.add(agent);
                // Initialize agent metrics even before timing data comes in
                if (!metrics.agents[agent]) {
                    metrics.agents[agent] = { total_ms: 0, count: 0 };
                }
            }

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
                metrics.active_agents.add(agent);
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

            // Detect completion
            if (line.includes('[COMPLETE]') || line.includes('SDLC Complete') || line.includes('SDLC Process Completed Successfully')) {
                // Update project status to completed
                const previousStatus = this.projectStatus;
                this.projectStatus = 'completed';

                // Update border if status changed
                if (previousStatus !== 'completed') {
                    this.updateBorder();
                    this.stopPolling(); // Stop polling when complete

                    // Refresh the main dashboard to update project status
                    if (window.dashboard) {
                        window.dashboard.loadProjects();
                    }
                }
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

        // Agent breakdown card - use active_agents set size for immediate updates
        const agentCount = metrics.active_agents ? metrics.active_agents.size : Object.keys(metrics.agents).length;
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

    // Make dashboard globally accessible for log viewer completion callback
    window.dashboard = dashboard;
});
