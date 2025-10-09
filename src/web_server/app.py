"""
Flask web server for SDLC Framework management interface.

This module provides a REST API for managing SDLC projects, including:
- Starting new projects
- Monitoring running processes
- Viewing logs
- Killing processes
"""

import os
import logging
from typing import Dict, Any, Tuple
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from .process_manager import ProcessManager
from .data_store import DataStore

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
CORS(app)

# Initialize managers
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
os.makedirs(DATA_DIR, exist_ok=True)

data_store = DataStore(os.path.join(DATA_DIR, 'projects.json'))
process_manager = ProcessManager()


@app.route('/api/health', methods=['GET'])
def health_check() -> Tuple[Dict[str, str], int]:
    """
    Health check endpoint.

    Returns:
        Tuple of (response dict, status code)
    """
    return jsonify({'status': 'healthy'}), 200


@app.route('/api/projects', methods=['GET'])
def list_projects() -> Tuple[Dict[str, Any], int]:
    """
    List all projects.

    Returns:
        Tuple of (response dict containing projects list, status code)
    """
    try:
        projects = data_store.list_projects()
        return jsonify({'projects': projects}), 200
    except Exception as e:
        logger.error(f"Error listing projects: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/projects', methods=['POST'])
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
        return jsonify({'error': 'No JSON data provided'}), 400

    try:
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400

        # Validate required fields
        if 'path' not in data:
            return jsonify({'error': 'Missing required field: path'}), 400

        project_path = data['path']
        git_enabled = data.get('git_enabled', False)
        max_turns = data.get('max_turns', 200)

        # Validate path exists
        if not os.path.exists(project_path):
            return jsonify({'error': f'Path does not exist: {project_path}'}), 400

        # Start the process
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

    except Exception as e:
        logger.error(f"Error creating project: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/projects/<project_id>', methods=['GET'])
def get_project(project_id: str) -> Tuple[Dict[str, Any], int]:
    """
    Get project details by ID.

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

        return jsonify({'project': project}), 200

    except Exception as e:
        logger.error(f"Error getting project {project_id}: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/projects/<project_id>', methods=['DELETE'])
def delete_project(project_id: str) -> Tuple[Dict[str, str], int]:
    """
    Kill a running project process.

    Args:
        project_id: UUID of the project

    Returns:
        Tuple of (response dict with status message, status code)
    """
    try:
        project = data_store.get_project(project_id)

        if not project:
            return jsonify({'error': 'Project not found'}), 404

        pid = project.get('pid')
        if not pid:
            return jsonify({'error': 'No PID associated with project'}), 400

        # Kill the process
        killed = process_manager.kill_project(pid)

        if killed:
            # Update project status
            data_store.update_project(project_id, {'status': 'killed'})
            logger.info(f"Killed project {project_id} (PID {pid})")
            return jsonify({'message': 'Project killed successfully'}), 200
        else:
            return jsonify({'message': 'Process already terminated'}), 200

    except Exception as e:
        logger.error(f"Error deleting project {project_id}: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/projects/<project_id>/logs', methods=['GET'])
def get_project_logs(project_id: str) -> Tuple[Dict[str, Any], int]:
    """
    Get project logs.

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
        if not log_path or not os.path.exists(log_path):
            return jsonify({'error': 'Log file not found'}), 404

        # Read log file
        with open(log_path, 'r') as f:
            logs = f.read()

        return jsonify({'logs': logs}), 200

    except Exception as e:
        logger.error(f"Error getting logs for project {project_id}: {e}")
        return jsonify({'error': str(e)}), 500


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
