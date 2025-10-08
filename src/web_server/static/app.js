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
        try {
            const response = await fetch(`/api/projects/${projectId}/logs`);
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            const data = await response.json();

            // Create a simple modal to display logs
            const modal = document.createElement('div');
            modal.className = 'fixed inset-0 z-50 flex items-center justify-center p-4 bg-black bg-opacity-50';
            modal.innerHTML = `
                <div class="bg-white rounded-lg shadow-xl max-w-4xl w-full max-h-[80vh] flex flex-col">
                    <div class="flex items-center justify-between p-4 border-b">
                        <h3 class="text-lg font-semibold">Project Logs</h3>
                        <button class="text-gray-400 hover:text-gray-600 close-modal">
                            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                            </svg>
                        </button>
                    </div>
                    <div class="flex-1 overflow-auto p-4">
                        <pre class="text-sm font-mono bg-gray-50 p-4 rounded">${this.escapeHtml(data.logs)}</pre>
                    </div>
                </div>
            `;

            document.body.appendChild(modal);

            // Close modal on button click or background click
            modal.querySelector('.close-modal').addEventListener('click', () => modal.remove());
            modal.addEventListener('click', (e) => {
                if (e.target === modal) modal.remove();
            });

        } catch (error) {
            console.error('Error viewing logs:', error);
            this.showError(`Failed to load logs: ${error.message}`);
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


// Initialize application when DOM is ready
let dashboard, dialog;

document.addEventListener('DOMContentLoaded', () => {
    dashboard = new Dashboard();
    dialog = new ProjectStartDialog();

    dashboard.init();
    dialog.init();
});
