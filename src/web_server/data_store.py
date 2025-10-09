"""
JSON Data Store for SDLC Framework.

This module provides simple JSON-based persistence with:
- Atomic writes (using temp file + rename)
- File locking for concurrency
- CRUD operations for projects
"""

import os
import json
import fcntl
import tempfile
import uuid
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from contextlib import contextmanager

logger = logging.getLogger(__name__)


class DataStore:
    """Simple JSON-based data store for project metadata."""

    def __init__(self, data_path: str) -> None:
        """
        Initialize data store.

        Args:
            data_path: Path to JSON data file
        """
        self.data_path = data_path
        self._ensure_data_file()

    def _ensure_data_file(self) -> None:
        """Ensure data file exists with proper structure."""
        if not os.path.exists(self.data_path):
            os.makedirs(os.path.dirname(self.data_path), exist_ok=True)
            initial_data = {
                'version': '1.0',
                'projects': []
            }
            self._atomic_write(initial_data)
            logger.info(f"Created new data store at {self.data_path}")

    @contextmanager
    def _file_lock(self):
        """
        Context manager for file locking.

        Yields:
            File object with exclusive lock
        """
        lock_file = f"{self.data_path}.lock"
        try:
            with open(lock_file, 'w') as lock:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
                try:
                    yield lock
                finally:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
        finally:
            # Clean up lock file
            try:
                if os.path.exists(lock_file):
                    os.remove(lock_file)
            except Exception as e:
                logger.warning(f"Could not remove lock file: {e}")

    def _atomic_write(self, data: Dict[str, Any]) -> None:
        """
        Atomically write data to file.

        Args:
            data: Dictionary to write

        Raises:
            IOError: If write fails
        """
        dir_path = os.path.dirname(self.data_path)
        fd, tmp_path = tempfile.mkstemp(dir=dir_path, suffix='.tmp')

        try:
            with os.fdopen(fd, 'w') as f:
                json.dump(data, f, indent=2)
                f.flush()
                os.fsync(f.fileno())

            # Atomic rename
            os.replace(tmp_path, self.data_path)
            logger.debug(f"Atomically wrote data to {self.data_path}")

        except Exception as e:
            # Clean up temp file on error
            try:
                os.unlink(tmp_path)
            except:
                pass
            raise IOError(f"Failed to write data: {e}")

    def _load_data(self) -> Dict[str, Any]:
        """
        Load data from file.

        Returns:
            Data dictionary

        Raises:
            ValueError: If JSON is invalid
        """
        try:
            # Handle missing or empty file
            if not os.path.exists(self.data_path) or os.path.getsize(self.data_path) == 0:
                return {'version': '1.0', 'projects': []}

            with open(self.data_path, 'r') as f:
                data = json.load(f)
                return data
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in data file: {e}")
            raise ValueError(f"Corrupted data file: {e}")
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            raise

    def save_project(self, project_data: Dict[str, Any]) -> str:
        """
        Create a new project.

        Args:
            project_data: Project metadata

        Returns:
            Project UUID

        Raises:
            IOError: If save fails
        """
        with self._file_lock():
            data = self._load_data()

            # Generate UUID
            project_id = str(uuid.uuid4())

            # Add metadata
            now = datetime.utcnow().isoformat() + 'Z'
            project = {
                'id': project_id,
                'created_at': now,
                'updated_at': now,
                'end_time': None,  # Track when process completes
                'status': project_data.get('status', 'running'),  # Track process status
                # ISSUE #4: Add metrics tracking fields
                'turns_used': 0,
                'max_turns': project_data.get('max_turns', 100),
                'active_agents': [],
                'total_time_ms': 0,
                **project_data
            }

            data['projects'].append(project)
            self._atomic_write(data)

            logger.info(f"Saved project {project_id}")
            return project_id

    def get_project(self, project_id: str) -> Optional[Dict[str, Any]]:
        """
        Get project by ID.

        Args:
            project_id: Project UUID

        Returns:
            Project dict or None if not found
        """
        with self._file_lock():
            data = self._load_data()

            for project in data['projects']:
                if project['id'] == project_id:
                    return project

            return None

    def list_projects(self) -> List[Dict[str, Any]]:
        """
        Get all projects.

        Returns:
            List of project dictionaries
        """
        with self._file_lock():
            data = self._load_data()
            return data['projects']

    def update_project(self, project_id: str, updates: Dict[str, Any]) -> bool:
        """
        Update project fields.

        Args:
            project_id: Project UUID
            updates: Fields to update

        Returns:
            True if updated, False if not found
        """
        with self._file_lock():
            data = self._load_data()

            for project in data['projects']:
                if project['id'] == project_id:
                    # Update fields
                    project.update(updates)
                    project['updated_at'] = datetime.utcnow().isoformat() + 'Z'

                    self._atomic_write(data)
                    logger.info(f"Updated project {project_id}")
                    return True

            logger.warning(f"Project {project_id} not found for update")
            return False

    def delete_project(self, project_id: str) -> bool:
        """
        Delete project.

        Args:
            project_id: Project UUID

        Returns:
            True if deleted, False if not found
        """
        with self._file_lock():
            data = self._load_data()

            initial_count = len(data['projects'])
            data['projects'] = [p for p in data['projects'] if p['id'] != project_id]

            if len(data['projects']) < initial_count:
                self._atomic_write(data)
                logger.info(f"Deleted project {project_id}")
                return True

            logger.warning(f"Project {project_id} not found for deletion")
            return False

    def update_metrics(self, project_id: str, metrics: Dict[str, Any]) -> bool:
        """
        Update project metrics (turns_used, active_agents, total_time_ms).

        Args:
            project_id: Project UUID
            metrics: Dict containing metric updates

        Returns:
            True if updated, False if not found
        """
        # Extract only the metrics we care about
        updates = {}
        if 'turns_used' in metrics:
            updates['turns_used'] = int(metrics['turns_used'])
        if 'active_agents' in metrics:
            # active_agents can be either an int (count) or a list
            if isinstance(metrics['active_agents'], (list, tuple)):
                updates['active_agents'] = list(metrics['active_agents'])
            else:
                # If it's an int, just store it as-is
                updates['active_agents'] = int(metrics['active_agents'])
        if 'total_time_ms' in metrics:
            updates['total_time_ms'] = int(metrics['total_time_ms'])

        if updates:
            return self.update_project(project_id, updates)
        return False
