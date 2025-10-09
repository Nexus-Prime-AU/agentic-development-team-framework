"""
Flask web server for SDLC Framework management interface.

This module provides a REST API for managing SDLC projects, including:
- Starting new projects
- Monitoring running processes
- Viewing logs
- Killing processes
"""

import os
import json
import logging
from typing import Dict, Any, Tuple, Optional
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from .process_manager import ProcessManager
from .data_store import DataStore
from .security import (
    PathValidator,
    InputValidator,
    require_auth,
    add_security_headers
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
# Static folder is relative to this file's directory
STATIC_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static')
app = Flask(__name__, static_folder=STATIC_FOLDER, static_url_path='/static')

# Configure CORS properly (restricted origins)
ALLOWED_ORIGINS = os.environ.get('CORS_ORIGINS', 'http://localhost:5000').split(',')
CORS(app, resources={
    r"/api/*": {
        "origins": ALLOWED_ORIGINS,
        "methods": ["GET", "POST", "DELETE"],
        "allow_headers": ["Content-Type", "X-API-Key"],
        "supports_credentials": False
    }
})

# Initialize managers
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
LOGS_DIR = os.path.join(PROJECT_ROOT, 'logs')
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

data_store = DataStore(os.path.join(DATA_DIR, 'projects.json'))
process_manager = ProcessManager()
path_validator = PathValidator(LOGS_DIR)

# Add security headers to all responses
@app.after_request
def apply_security_headers(response):
    """Apply security headers to all responses."""
    return add_security_headers(response)


def poll_project_metrics(project_path: Optional[str]) -> Optional[Dict[str, Any]]:
    """
    Poll metrics from target project's metrics.json file.

    Args:
        project_path: Path to the target project

    Returns:
        Metrics dict or None if unavailable
    """
    if not project_path:
        return None

    try:
        metrics_file = Path(project_path) / "logs" / "metrics.json"

        if not metrics_file.exists():
            return None

        with open(metrics_file, 'r') as f:
            metrics = json.load(f)

        return metrics

    except Exception as e:
        logger.debug(f"Error polling metrics from {project_path}: {e}")
        return None


@app.route('/api/health', methods=['GET'])
def health_check() -> Tuple[Dict[str, str], int]:
    """
    Health check endpoint.

    Returns:
        Tuple of (response dict, status code)
    """
    return jsonify({'status': 'healthy'}), 200


@app.route('/api/projects', methods=['GET'])
@require_auth
def list_projects() -> Tuple[Dict[str, Any], int]:
    """
    List all projects.

    Returns:
        Tuple of (response dict containing projects list, status code)
    """
    try:
        from datetime import datetime
        projects = data_store.list_projects()

        # ISSUE #5: Check each running project to see if it completed
        for project in projects:
            if project.get('pid') and project.get('status') == 'running':
                is_running = process_manager.get_process_status(project['pid'])
                if not is_running:
                    # Process completed, update status
                    data_store.update_project(project['id'], {
                        'status': 'completed',
                        'end_time': datetime.utcnow().isoformat() + 'Z'
                    })
                    project['status'] = 'completed'
                    project['end_time'] = datetime.utcnow().isoformat() + 'Z'

        return jsonify({'projects': projects}), 200
    except Exception as e:
        logger.error(f"Error listing projects: {e}", exc_info=True)
        return jsonify({'error': 'Failed to list projects'}), 500


@app.route('/api/projects', methods=['POST'])
@require_auth
def create_project() -> Tuple[Dict[str, Any], int]:
    """
    Start a new SDLC project.

    Expected JSON body:
    {
        "path": "/absolute/path/to/project",
        "git_enabled": true,
        "max_turns": 200
    }

    Returns:
        Tuple of (response dict with project_id, status code)
    """
    # Check Content-Type first
    if not request.is_json:
        return jsonify({'error': 'Content-Type must be application/json'}), 400

    try:
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400

        # Validate required fields
        if 'path' not in data:
            return jsonify({'error': 'Missing required field: path'}), 400

        project_path = data['path']
        git_enabled = bool(data.get('git_enabled', False))
        max_turns = data.get('max_turns', 200)

        # Validate max_turns
        try:
            max_turns = InputValidator.validate_max_turns(max_turns)
        except ValueError as e:
            return jsonify({'error': str(e)}), 400

        # Start the process (path validation happens in ProcessManager)
        pid, log_path = process_manager.start_project(project_path, max_turns, git_enabled)

        # Create project metadata
        project_data = {
            'name': os.path.basename(project_path),
            'path': project_path,
            'pid': pid,
            'git_enabled': git_enabled,
            'max_turns': max_turns,
            'log_path': log_path,
            'status': 'running'
        }

        project_id = data_store.save_project(project_data)

        logger.info(f"Started project {project_id} with PID {pid}")

        return jsonify({
            'project_id': project_id,
            'pid': pid,
            'log_path': log_path
        }), 201

    except ValueError as e:
        # Validation errors
        logger.warning(f"Validation error creating project: {e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        # Internal errors - don't expose details
        logger.error(f"Error creating project: {e}", exc_info=True)
        return jsonify({'error': 'Failed to create project'}), 500


@app.route('/api/projects/<project_id>', methods=['GET'])
@require_auth
def get_project(project_id: str) -> Tuple[Dict[str, Any], int]:
    """
    Get project details by ID with real-time metrics.

    Args:
        project_id: UUID of the project

    Returns:
        Tuple of (response dict with project details, status code)
    """
    try:
        project = data_store.get_project(project_id)

        if not project:
            return jsonify({'error': 'Project not found'}), 404

        # Check if process is still running
        if project.get('pid'):
            is_running = process_manager.get_process_status(project['pid'])
            project['is_running'] = is_running

            # ISSUE #5: If process completed but status still shows running, update to completed
            if not is_running and project.get('status') == 'running':
                from datetime import datetime
                data_store.update_project(project_id, {
                    'status': 'completed',
                    'end_time': datetime.utcnow().isoformat() + 'Z'
                })
                # Refresh project data with updated status
                project = data_store.get_project(project_id)

            # ISSUE #4: Poll metrics from target project if running
            if is_running:
                metrics = poll_project_metrics(project.get('path'))
                if metrics:
                    # Update metrics in database
                    data_store.update_metrics(project_id, metrics)
                    # Refresh project data with updated metrics
                    project = data_store.get_project(project_id)

        return jsonify({'project': project}), 200

    except Exception as e:
        logger.error(f"Error getting project {project_id}: {e}", exc_info=True)
        return jsonify({'error': 'Failed to retrieve project'}), 500


@app.route('/api/projects/<project_id>', methods=['DELETE'])
@require_auth
def delete_project(project_id: str) -> Tuple[Dict[str, str], int]:
    """
    Delete a project. For running projects, kills the process first.
    For finished projects, removes from data store.

    Args:
        project_id: UUID of the project

    Returns:
        Tuple of (response dict with status message, status code)
    """
    try:
        project = data_store.get_project(project_id)

        if not project:
            return jsonify({'error': 'Project not found'}), 404

        status = project.get('status', 'unknown')
        pid = project.get('pid')

        # Check if project is finished (completed, killed, or failed)
        if status in ('completed', 'killed', 'failed'):
            # Project is finished, just delete from data store
            success = data_store.delete_project(project_id)
            if success:
                logger.info(f"Deleted finished project {project_id}")
                return jsonify({'message': 'Project deleted successfully'}), 200
            else:
                logger.error(f"Failed to delete project {project_id} from data store")
                return jsonify({'error': 'Failed to delete project'}), 500

        # Project is running, need to kill process first
        if not pid:
            return jsonify({'error': 'No PID associated with running project'}), 400

        # Kill the process and get termination metadata
        result = process_manager.kill_project(pid)

        # SECURITY FIX (CRITICAL-003): Validate result structure to prevent KeyError
        required_keys = {'end_time', 'status'}
        if not isinstance(result, dict) or not required_keys.issubset(result.keys()):
            logger.error(f"Invalid kill_project result structure: {result}")
            return jsonify({'error': 'Failed to kill project'}), 500

        # Update project with end_time and status
        data_store.update_project(project_id, {
            'end_time': result['end_time'],
            'status': result['status']
        })

        if result['success']:
            logger.info(f"Killed project {project_id} (PID {pid})")
            return jsonify({'message': 'Project killed successfully'}), 200
        else:
            logger.info(f"Project {project_id} (PID {pid}) already terminated")
            return jsonify({'message': 'Process already terminated'}), 200

    except Exception as e:
        logger.error(f"Error deleting project {project_id}: {e}", exc_info=True)
        return jsonify({'error': 'Failed to delete project'}), 500


@app.route('/api/projects/<project_id>/logs', methods=['GET'])
@require_auth
def get_project_logs(project_id: str) -> Tuple[Dict[str, Any], int]:
    """
    Get project logs with path validation and size limits.

    Args:
        project_id: UUID of the project

    Returns:
        Tuple of (response dict with log content, status code)
    """
    try:
        project = data_store.get_project(project_id)

        if not project:
            return jsonify({'error': 'Project not found'}), 404

        log_path = project.get('log_path')
        if not log_path:
            return jsonify({'error': 'No log file configured'}), 404

        # Validate log path to prevent path traversal (VULN-002 fix)
        try:
            validated_path = path_validator.validate_log_path(log_path)
        except ValueError as e:
            logger.warning(f"Invalid log path requested for project {project_id}: {e}")
            return jsonify({'error': 'Invalid log file path'}), 400

        # Check file size and limit reading (DoS prevention)
        MAX_LOG_SIZE = 10 * 1024 * 1024  # 10MB
        file_size = validated_path.stat().st_size

        if file_size > MAX_LOG_SIZE:
            # Return tail only for large files
            logger.info(f"Log file too large ({file_size} bytes), returning tail only")
            with open(validated_path, 'r', encoding='utf-8', errors='ignore') as f:
                # Read last N lines
                lines = f.readlines()
                logs = ''.join(lines[-1000:])  # Last 1000 lines
                logger.info(f"Returned tail of large log file: {validated_path}")
        else:
            # Read entire file for small logs
            with open(validated_path, 'r', encoding='utf-8', errors='ignore') as f:
                logs = f.read()

        return jsonify({'logs': logs}), 200

    except ValueError as e:
        # Validation errors
        logger.warning(f"Validation error getting logs for project {project_id}: {e}")
        return jsonify({'error': 'Invalid request'}), 400
    except Exception as e:
        # Internal errors - don't expose details
        logger.error(f"Error getting logs for project {project_id}: {e}", exc_info=True)
        return jsonify({'error': 'Failed to read logs'}), 500


@app.route('/')
def index() -> str:
    """
    Serve the main dashboard HTML.

    Returns:
        HTML content
    """
    static_dir = os.path.join(os.path.dirname(__file__), 'static')
    if os.path.exists(os.path.join(static_dir, 'index.html')):
        return send_from_directory(static_dir, 'index.html')
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>SDLC Framework Manager</title>
    </head>
    <body>
        <h1>SDLC Framework Manager</h1>
        <p>Dashboard UI coming soon...</p>
    </body>
    </html>
    """


@app.errorhandler(404)
def not_found(error: Any) -> Tuple[Dict[str, str], int]:
    """
    Handle 404 errors.

    Args:
        error: The error object

    Returns:
        Tuple of (error response dict, status code)
    """
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error: Any) -> Tuple[Dict[str, str], int]:
    """
    Handle 500 errors.

    Args:
        error: The error object

    Returns:
        Tuple of (error response dict, status code)
    """
    logger.error(f"Internal error: {error}")
    return jsonify({'error': 'Internal server error'}), 500


def main() -> None:
    """Run the Flask application."""
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'

    logger.info(f"Starting web server on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug)


if __name__ == '__main__':
    main()
