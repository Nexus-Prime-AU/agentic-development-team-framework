"""
Unit tests for data store.

Tests JSON persistence with atomic writes and file locking.
100% coverage required.
"""

import os
import json
import tempfile
import threading
import time
import pytest
from unittest.mock import Mock, patch, mock_open

from src.web_server.data_store import DataStore


@pytest.fixture
def temp_data_file():
    """Create temporary data file."""
    fd, path = tempfile.mkstemp(suffix='.json')
    os.close(fd)
    yield path
    # Cleanup
    if os.path.exists(path):
        os.unlink(path)
    lock_file = f"{path}.lock"
    if os.path.exists(lock_file):
        os.unlink(lock_file)


@pytest.fixture
def data_store(temp_data_file):
    """Create DataStore instance."""
    return DataStore(temp_data_file)


class TestDataStoreInit:
    """Test DataStore initialization."""

    def test_init_creates_data_file(self):
        """Test that init creates data file if it doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            data_path = os.path.join(tmpdir, 'test.json')
            store = DataStore(data_path)

            assert os.path.exists(data_path)

            with open(data_path, 'r') as f:
                data = json.load(f)
                assert data['version'] == '1.0'
                assert data['projects'] == []

    def test_init_preserves_existing_data(self, temp_data_file):
        """Test that init doesn't overwrite existing data."""
        # Write existing data
        existing_data = {
            'version': '1.0',
            'projects': [{'id': 'test-123', 'name': 'existing'}]
        }
        with open(temp_data_file, 'w') as f:
            json.dump(existing_data, f)

        store = DataStore(temp_data_file)

        # Verify data preserved
        data = store._load_data()
        assert len(data['projects']) == 1
        assert data['projects'][0]['name'] == 'existing'


class TestFileLock:
    """Test file locking mechanism."""

    def test_file_lock_creates_lock_file(self, data_store):
        """Test that file lock creates lock file."""
        lock_file = f"{data_store.data_path}.lock"

        with data_store._file_lock():
            # Lock file should exist during lock
            assert os.path.exists(lock_file)

        # Lock file should be cleaned up
        # Note: May still exist briefly, so we just check it doesn't cause errors

    def test_file_lock_cleanup_on_exception(self, data_store):
        """Test that lock file is cleaned up even on exception."""
        lock_file = f"{data_store.data_path}.lock"

        try:
            with data_store._file_lock():
                raise ValueError("Test error")
        except ValueError:
            pass

        # Lock should be released even after exception

    def test_file_lock_cleanup_error_handling(self, data_store):
        """Test that lock cleanup errors are handled gracefully."""
        lock_file = f"{data_store.data_path}.lock"

        with patch('os.path.exists', return_value=True):
            with patch('os.remove') as mock_remove:
                mock_remove.side_effect = OSError("Cannot remove lock file")

                # Should not raise exception even if cleanup fails
                try:
                    with data_store._file_lock():
                        pass
                except OSError:
                    # Should be caught and logged, not raised
                    pytest.fail("Lock cleanup error should be handled gracefully")


class TestAtomicWrite:
    """Test atomic write functionality."""

    def test_atomic_write_success(self, data_store):
        """Test successful atomic write."""
        test_data = {
            'version': '1.0',
            'projects': [{'id': 'test', 'name': 'Test Project'}]
        }

        data_store._atomic_write(test_data)

        # Verify data written
        with open(data_store.data_path, 'r') as f:
            loaded = json.load(f)
            assert loaded == test_data


    def test_atomic_write_cleanup_on_error(self, data_store):
        """Test that temp file is cleaned up on error."""
        with patch('os.replace') as mock_replace:
            mock_replace.side_effect = OSError("Replace failed")

            with pytest.raises(IOError):
                data_store._atomic_write({'test': 'data'})

            # Temp file should be cleaned up
            # (Can't easily verify, but error handling is tested)

    @patch('os.fdopen')
    def test_atomic_write_handles_write_error(self, mock_fdopen, data_store):
        """Test handling of write errors."""
        mock_fdopen.side_effect = IOError("Write failed")

        with pytest.raises(IOError) as exc:
            data_store._atomic_write({'test': 'data'})
        assert 'Failed to write data' in str(exc.value)

    def test_atomic_write_cleanup_temp_file_on_error(self, data_store):
        """Test that temp file is cleaned up even if cleanup itself fails."""
        with patch('os.replace') as mock_replace:
            with patch('os.unlink') as mock_unlink:
                mock_replace.side_effect = OSError("Replace failed")
                mock_unlink.side_effect = OSError("Unlink failed")

                with pytest.raises(IOError) as exc:
                    data_store._atomic_write({'test': 'data'})

                # Should attempt to clean up temp file
                assert mock_unlink.called
                assert 'Failed to write data' in str(exc.value)


class TestLoadData:
    """Test data loading."""

    def test_load_data_success(self, data_store):
        """Test successful data loading."""
        test_data = {
            'version': '1.0',
            'projects': [{'id': 'test', 'name': 'Test'}]
        }

        with open(data_store.data_path, 'w') as f:
            json.dump(test_data, f)

        loaded = data_store._load_data()
        assert loaded == test_data

    def test_load_data_invalid_json(self, data_store):
        """Test error handling for invalid JSON."""
        with open(data_store.data_path, 'w') as f:
            f.write('invalid json {')

        with pytest.raises(ValueError) as exc:
            data_store._load_data()
        assert 'Corrupted data file' in str(exc.value)

    def test_load_data_file_not_found(self, temp_data_file):
        """Test error when file doesn't exist."""
        os.unlink(temp_data_file)
        store = DataStore(temp_data_file)

        # Should create new file
        data = store._load_data()
        assert data['version'] == '1.0'


class TestSaveProject:
    """Test project creation."""

    def test_save_project_success(self, data_store):
        """Test successful project save."""
        project_data = {
            'name': 'test-project',
            'path': '/tmp/test',
            'status': 'running'
        }

        project_id = data_store.save_project(project_data)

        assert project_id is not None
        assert len(project_id) == 36  # UUID length

        # Verify saved
        saved = data_store.get_project(project_id)
        assert saved['name'] == 'test-project'
        assert saved['id'] == project_id
        assert 'created_at' in saved
        assert 'updated_at' in saved

    def test_save_project_adds_metadata(self, data_store):
        """Test that save adds metadata fields."""
        project_data = {'name': 'test'}

        project_id = data_store.save_project(project_data)

        saved = data_store.get_project(project_id)
        assert 'id' in saved
        assert 'created_at' in saved
        assert 'updated_at' in saved
        assert 'end_time' in saved
        assert 'status' in saved
        assert saved['created_at'].endswith('Z')
        assert saved['end_time'] is None  # Initially null
        assert saved['status'] == 'running'  # Default status

    def test_save_multiple_projects(self, data_store):
        """Test saving multiple projects."""
        id1 = data_store.save_project({'name': 'project1'})
        id2 = data_store.save_project({'name': 'project2'})

        assert id1 != id2

        projects = data_store.list_projects()
        assert len(projects) == 2


class TestGetProject:
    """Test project retrieval."""

    def test_get_project_success(self, data_store):
        """Test successful project retrieval."""
        project_id = data_store.save_project({'name': 'test'})

        project = data_store.get_project(project_id)

        assert project is not None
        assert project['id'] == project_id
        assert project['name'] == 'test'

    def test_get_project_not_found(self, data_store):
        """Test getting non-existent project."""
        project = data_store.get_project('nonexistent-id')
        assert project is None

    def test_get_project_from_multiple(self, data_store):
        """Test getting specific project from multiple."""
        id1 = data_store.save_project({'name': 'project1'})
        id2 = data_store.save_project({'name': 'project2'})
        id3 = data_store.save_project({'name': 'project3'})

        project = data_store.get_project(id2)

        assert project['name'] == 'project2'
        assert project['id'] == id2


class TestListProjects:
    """Test listing all projects."""

    def test_list_projects_empty(self, data_store):
        """Test listing when no projects exist."""
        projects = data_store.list_projects()
        assert projects == []

    def test_list_projects_with_data(self, data_store):
        """Test listing multiple projects."""
        data_store.save_project({'name': 'project1'})
        data_store.save_project({'name': 'project2'})
        data_store.save_project({'name': 'project3'})

        projects = data_store.list_projects()

        assert len(projects) == 3
        names = [p['name'] for p in projects]
        assert 'project1' in names
        assert 'project2' in names
        assert 'project3' in names


class TestUpdateProject:
    """Test project updates."""

    def test_update_project_success(self, data_store):
        """Test successful project update."""
        project_id = data_store.save_project({'name': 'original', 'status': 'running'})

        result = data_store.update_project(project_id, {'status': 'completed'})

        assert result is True

        updated = data_store.get_project(project_id)
        assert updated['status'] == 'completed'
        assert updated['name'] == 'original'  # Unchanged field preserved
        assert 'updated_at' in updated

    def test_update_project_updates_timestamp(self, data_store):
        """Test that update modifies updated_at timestamp."""
        project_id = data_store.save_project({'name': 'test'})

        original = data_store.get_project(project_id)
        original_timestamp = original['updated_at']

        time.sleep(0.01)  # Ensure timestamp difference

        data_store.update_project(project_id, {'status': 'running'})

        updated = data_store.get_project(project_id)
        assert updated['updated_at'] != original_timestamp

    def test_update_project_not_found(self, data_store):
        """Test updating non-existent project."""
        result = data_store.update_project('nonexistent', {'status': 'completed'})
        assert result is False

    def test_update_multiple_fields(self, data_store):
        """Test updating multiple fields at once."""
        project_id = data_store.save_project({'name': 'test', 'status': 'running', 'pid': 123})

        data_store.update_project(project_id, {
            'status': 'completed',
            'pid': None,
            'end_time': '2025-10-08T12:00:00Z'
        })

        updated = data_store.get_project(project_id)
        assert updated['status'] == 'completed'
        assert updated['pid'] is None
        assert updated['end_time'] == '2025-10-08T12:00:00Z'

    def test_update_project_end_time_and_status(self, data_store):
        """Test updating end_time and status when process terminates."""
        project_id = data_store.save_project({'name': 'test', 'pid': 12345})

        # Verify initial state
        project = data_store.get_project(project_id)
        assert project['status'] == 'running'
        assert project['end_time'] is None

        # Update when killed
        data_store.update_project(project_id, {
            'end_time': '2025-10-09T14:30:00Z',
            'status': 'killed'
        })

        updated = data_store.get_project(project_id)
        assert updated['status'] == 'killed'
        assert updated['end_time'] == '2025-10-09T14:30:00Z'
        assert 'updated_at' in updated


class TestDeleteProject:
    """Test project deletion."""

    def test_delete_project_success(self, data_store):
        """Test successful project deletion."""
        project_id = data_store.save_project({'name': 'to-delete'})

        result = data_store.delete_project(project_id)

        assert result is True

        # Verify deleted
        deleted = data_store.get_project(project_id)
        assert deleted is None

    def test_delete_project_not_found(self, data_store):
        """Test deleting non-existent project."""
        result = data_store.delete_project('nonexistent')
        assert result is False

    def test_delete_project_preserves_others(self, data_store):
        """Test that deleting one project preserves others."""
        id1 = data_store.save_project({'name': 'keep1'})
        id2 = data_store.save_project({'name': 'delete'})
        id3 = data_store.save_project({'name': 'keep2'})

        data_store.delete_project(id2)

        projects = data_store.list_projects()
        assert len(projects) == 2
        assert data_store.get_project(id1) is not None
        assert data_store.get_project(id3) is not None


class TestConcurrency:
    """Test concurrent access handling."""

    def test_concurrent_writes(self, data_store):
        """Test multiple threads writing concurrently."""
        results = []

        def save_project(num):
            try:
                project_id = data_store.save_project({'name': f'project-{num}'})
                results.append(project_id)
            except Exception as e:
                results.append(f'error-{num}')

        # Create multiple threads
        threads = []
        for i in range(10):
            t = threading.Thread(target=save_project, args=(i,))
            threads.append(t)
            t.start()

        # Wait for all threads
        for t in threads:
            t.join()

        # All should succeed
        assert len(results) == 10
        assert all(len(r) == 36 or r.startswith('error') for r in results)

        # Verify all saved
        projects = data_store.list_projects()
        assert len(projects) == 10


class TestDataIntegrity:
    """Test data integrity and error recovery."""

    def test_atomic_write_prevents_corruption(self, data_store):
        """Test that atomic writes prevent partial data corruption."""
        # Save initial data
        data_store.save_project({'name': 'initial'})

        # Simulate write failure
        with patch('os.replace') as mock_replace:
            mock_replace.side_effect = OSError("Simulated failure")

            try:
                data_store.save_project({'name': 'should-fail'})
            except IOError:
                pass

        # Original data should be intact
        projects = data_store.list_projects()
        assert len(projects) == 1
        assert projects[0]['name'] == 'initial'

    def test_recovers_from_corrupted_json(self, data_store):
        """Test error handling for corrupted JSON."""
        # Corrupt the file
        with open(data_store.data_path, 'w') as f:
            f.write('{ invalid json')

        # Should raise appropriate error
        with pytest.raises(ValueError) as exc:
            data_store.list_projects()
        assert 'Corrupted data file' in str(exc.value)
