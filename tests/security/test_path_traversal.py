"""
Security Tests - Path Traversal Attack Prevention

Tests to verify that all path traversal attempts are properly blocked.
As recommended by Colin (Security Engineer) in the security re-review.
"""
import pytest
from pathlib import Path
from src.utils.path_validator import PathValidator


@pytest.mark.security
class TestPathTraversalPrevention:
    """Test suite for path traversal attack prevention"""

    def test_basic_traversal_attempt(self, temp_dir):
        """Test that basic path traversal attempts are rejected"""
        base_dir = temp_dir / "safe_zone"
        base_dir.mkdir(parents=True, exist_ok=True)

        # Create a file outside safe zone
        outside_dir = temp_dir / "outside"
        outside_dir.mkdir(parents=True, exist_ok=True)
        outside_file = outside_dir / "secret.txt"
        outside_file.write_text("Secret data")

        # Try to access using traversal
        traversal_path = base_dir / ".." / "outside" / "secret.txt"

        with pytest.raises(ValueError, match="outside allowed directory"):
            PathValidator.validate_path(traversal_path, base_dir, must_exist=True)

    def test_unix_style_traversal(self, temp_dir):
        """Test Unix-style path traversal attempts"""
        base_dir = temp_dir / "base"
        base_dir.mkdir(parents=True, exist_ok=True)

        dangerous_paths = [
            "../../../etc/passwd",
            "../../../../../../root/.ssh/id_rsa",
            "../../../etc/shadow",
            "path/with/../../traversal",
            "./../sensitive/data.txt"
        ]

        for dangerous_path in dangerous_paths:
            with pytest.raises(ValueError, match="outside allowed directory"):
                PathValidator.validate_path(
                    base_dir / dangerous_path,
                    base_dir,
                    must_exist=False
                )

    def test_windows_style_traversal(self, temp_dir):
        """Test Windows-style path traversal attempts"""
        base_dir = temp_dir / "base"
        base_dir.mkdir(parents=True, exist_ok=True)

        dangerous_paths = [
            "..\\..\\..\\windows\\system32",
            "..\\..\\..\\windows\\system32\\config\\sam",
            "path\\with\\..\\..\\traversal"
        ]

        for dangerous_path in dangerous_paths:
            # Windows paths will be converted by pathlib
            with pytest.raises(ValueError, match="outside allowed directory"):
                PathValidator.validate_path(
                    base_dir / dangerous_path,
                    base_dir,
                    must_exist=False
                )

    def test_absolute_path_rejection(self, temp_dir):
        """Test that absolute paths outside base are rejected"""
        base_dir = temp_dir / "base"
        base_dir.mkdir(parents=True, exist_ok=True)

        dangerous_paths = [
            "/etc/passwd",
            "/etc/shadow",
            "/root/.ssh/id_rsa",
            "/var/log/system.log"
        ]

        for dangerous_path in dangerous_paths:
            with pytest.raises(ValueError, match="outside allowed directory"):
                PathValidator.validate_path(
                    Path(dangerous_path),
                    base_dir,
                    must_exist=False
                )

    def test_symbolic_link_traversal(self, temp_dir):
        """Test that symbolic links cannot escape base directory"""
        base_dir = temp_dir / "base"
        base_dir.mkdir(parents=True, exist_ok=True)

        outside_dir = temp_dir / "outside"
        outside_dir.mkdir(parents=True, exist_ok=True)
        outside_file = outside_dir / "secret.txt"
        outside_file.write_text("Secret")

        # Create symlink from base to outside (Unix-like systems)
        try:
            link_path = base_dir / "link_to_outside"
            link_path.symlink_to(outside_file)

            # Even with symlink, resolved path should be caught
            with pytest.raises(ValueError, match="outside allowed directory"):
                PathValidator.validate_path(link_path, base_dir, must_exist=True)
        except OSError:
            # Skip on Windows or if symlinks not supported
            pytest.skip("Symlinks not supported on this platform")

    def test_filename_with_traversal(self):
        """Test that filenames with path components are rejected"""
        dangerous_filenames = [
            "../../../etc/passwd",
            "..\\..\\windows\\system32",
            "path/to/file.txt",
            "\\path\\to\\file.txt"
        ]

        for dangerous_filename in dangerous_filenames:
            with pytest.raises(ValueError, match="Invalid filename"):
                PathValidator.validate_filename(dangerous_filename)

    def test_file_pattern_traversal(self):
        """Test that file patterns with traversal are rejected"""
        dangerous_patterns = [
            "../../../etc/*",
            "../../sensitive/*.txt",
            "../../../root/.ssh/*"
        ]

        for dangerous_pattern in dangerous_patterns:
            with pytest.raises(ValueError, match="Invalid file pattern"):
                PathValidator.sanitize_file_pattern(dangerous_pattern)

    def test_null_byte_injection(self):
        """Test that null bytes in paths are rejected"""
        # Null bytes can be used to bypass filename checks
        with pytest.raises(ValueError, match="null bytes"):
            PathValidator.validate_filename("safe.txt\x00../../etc/passwd")

        with pytest.raises(ValueError, match="null bytes"):
            PathValidator.sanitize_file_pattern("*.txt\x00../../etc/*")

    def test_mixed_separators(self, temp_dir):
        """Test paths with mixed Unix/Windows separators"""
        base_dir = temp_dir / "base"
        base_dir.mkdir(parents=True, exist_ok=True)

        # Mixed separators can sometimes bypass checks
        dangerous_paths = [
            "..\\../etc/passwd",
            "../\\../windows/system32",
            "path\\/../../../etc/passwd"
        ]

        for dangerous_path in dangerous_paths:
            with pytest.raises(ValueError):
                PathValidator.validate_path(
                    base_dir / dangerous_path,
                    base_dir,
                    must_exist=False
                )

    def test_url_encoded_traversal(self):
        """Test URL-encoded traversal attempts"""
        # URL encoding shouldn't bypass checks
        dangerous_patterns = [
            "%2e%2e%2f%2e%2e%2fetc/passwd",  # ../../../etc/passwd
            "%2e%2e/%2e%2e/%2e%2e/etc/passwd"
        ]

        for dangerous_pattern in dangerous_patterns:
            # PathValidator should reject these as invalid patterns
            with pytest.raises(ValueError):
                PathValidator.sanitize_file_pattern(dangerous_pattern)

    def test_unicode_traversal(self):
        """Test Unicode variations of path traversal"""
        # Some systems might interpret Unicode differently
        dangerous_paths = [
            ".\u002e/.\u002e/etc/passwd",  # Unicode dots
            "\u002e\u002e/\u002e\u002e/etc/passwd"
        ]

        for dangerous_path in dangerous_paths:
            # Should be rejected as containing '..'
            with pytest.raises(ValueError):
                PathValidator.sanitize_file_pattern(dangerous_path)

    def test_valid_paths_accepted(self, temp_dir):
        """Test that legitimate paths within base are accepted"""
        base_dir = temp_dir / "base"
        base_dir.mkdir(parents=True, exist_ok=True)

        # Create valid subdirectories
        (base_dir / "subdir1").mkdir()
        (base_dir / "subdir2").mkdir()

        valid_file = base_dir / "subdir1" / "file.txt"
        valid_file.write_text("Safe content")

        # Should succeed
        validated = PathValidator.validate_path(valid_file, base_dir, must_exist=True)
        assert validated.exists()
        assert validated.is_relative_to(base_dir)

    def test_requirements_processor_path_validation(self, temp_dir):
        """Test that requirements processor validates paths correctly"""
        # This integration test verifies the requirements processor
        # uses path validation properly
        from src.requirements.processor import RequirementsProcessor

        req_dir = temp_dir / "requirements"
        req_dir.mkdir(parents=True, exist_ok=True)

        # Create requirements file
        req_file = req_dir / "001.txt"
        req_file.write_text("Test requirements")

        processor = RequirementsProcessor(str(req_dir))

        # Try to process file outside requirements dir using traversal
        with pytest.raises(ValueError, match="outside allowed directory"):
            processor.process_file(str(req_dir / ".." / ".." / "etc" / "passwd"))

    def test_context_manager_path_validation(self, temp_dir):
        """Test that context manager validates paths correctly"""
        from src.context.context_manager import ContextManager

        ctx_storage = temp_dir / "context_storage"
        ctx_storage.mkdir(parents=True, exist_ok=True)

        manager = ContextManager(str(ctx_storage))

        # Try to use traversal in process_id or agent_name
        with pytest.raises(ValueError, match="Invalid identifier"):
            manager._get_context_filepath("../../etc", "agent1")

        with pytest.raises(ValueError, match="Invalid identifier"):
            manager._get_context_filepath("process1", "../../../passwd")
