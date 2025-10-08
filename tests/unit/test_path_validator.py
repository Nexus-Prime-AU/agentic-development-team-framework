"""
Unit Tests - Path Validator

Comprehensive unit tests for the PathValidator utility class.
"""
import pytest
from pathlib import Path
from src.utils.path_validator import PathValidator


@pytest.mark.unit
class TestPathValidator:
    """Unit tests for PathValidator class"""

    def test_validate_path_within_base(self, temp_dir):
        """Test validation of path within base directory"""
        base_dir = temp_dir / "base"
        base_dir.mkdir()

        test_file = base_dir / "subdir" / "file.txt"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text("content")

        # Should succeed
        result = PathValidator.validate_path(test_file, base_dir, must_exist=True)
        assert result.is_relative_to(base_dir)

    def test_validate_path_outside_base_raises(self, temp_dir):
        """Test that path outside base directory raises ValueError"""
        base_dir = temp_dir / "base"
        base_dir.mkdir()

        outside_file = temp_dir / "outside.txt"

        with pytest.raises(ValueError, match="outside allowed directory"):
            PathValidator.validate_path(outside_file, base_dir, must_exist=False)

    def test_validate_path_must_exist_true(self, temp_dir):
        """Test must_exist=True requires file to exist"""
        base_dir = temp_dir / "base"
        base_dir.mkdir()

        nonexistent = base_dir / "nonexistent.txt"

        with pytest.raises(ValueError, match="does not exist"):
            PathValidator.validate_path(nonexistent, base_dir, must_exist=True)

    def test_validate_path_must_exist_false(self, temp_dir):
        """Test must_exist=False allows nonexistent files"""
        base_dir = temp_dir / "base"
        base_dir.mkdir()

        nonexistent = base_dir / "nonexistent.txt"

        # Should not raise
        result = PathValidator.validate_path(nonexistent, base_dir, must_exist=False)
        assert result.is_relative_to(base_dir)

    def test_validate_filename_valid(self):
        """Test validation of valid filenames"""
        valid_filenames = [
            "file.txt",
            "document.pdf",
            "report-2024.docx",
            "data_file.csv",
            "index.html"
        ]

        for filename in valid_filenames:
            result = PathValidator.validate_filename(filename)
            assert result == filename

    def test_validate_filename_with_path_separator(self):
        """Test that filenames with path separators are rejected"""
        invalid_filenames = [
            "path/to/file.txt",
            "dir\\file.txt",
            "/etc/passwd",
            "..\\..\\file.txt"
        ]

        for filename in invalid_filenames:
            with pytest.raises(ValueError, match="Invalid filename"):
                PathValidator.validate_filename(filename)

    def test_validate_filename_empty(self):
        """Test that empty filename is rejected"""
        with pytest.raises(ValueError, match="cannot be empty"):
            PathValidator.validate_filename("")

    def test_validate_filename_null_byte(self):
        """Test that filename with null byte is rejected"""
        with pytest.raises(ValueError, match="null bytes"):
            PathValidator.validate_filename("file\x00.txt")

    def test_sanitize_identifier_valid(self):
        """Test sanitization of valid identifiers"""
        valid_ids = [
            "agent-123",
            "process_456",
            "test-case-1",
            "ABC_123",
            "lower-case-id"
        ]

        for identifier in valid_ids:
            result = PathValidator.sanitize_identifier(identifier)
            assert result == identifier

    def test_sanitize_identifier_invalid(self):
        """Test that invalid identifiers are rejected"""
        invalid_ids = [
            "../../etc/passwd",
            "id with spaces",
            "id@special",
            "id$dollar",
            "id;semicolon",
            "id|pipe"
        ]

        for identifier in invalid_ids:
            with pytest.raises(ValueError, match="Invalid identifier"):
                PathValidator.sanitize_identifier(identifier)

    def test_sanitize_identifier_empty(self):
        """Test that empty identifier is rejected"""
        with pytest.raises(ValueError, match="cannot be empty"):
            PathValidator.sanitize_identifier("")

    def test_sanitize_branch_name_valid(self):
        """Test sanitization of valid branch names"""
        valid_branches = [
            "main",
            "feature/my-feature",
            "bugfix/issue-123",
            "release/v1.2.3",
            "hotfix/urgent_fix",
            "develop"
        ]

        for branch in valid_branches:
            result = PathValidator.sanitize_branch_name(branch)
            assert result == branch

    def test_sanitize_branch_name_invalid(self):
        """Test that invalid branch names are rejected"""
        invalid_branches = [
            "../../../etc",
            "branch; rm -rf /",
            "branch && malicious",
            "branch|pipe",
            "branch$command"
        ]

        for branch in invalid_branches:
            with pytest.raises(ValueError, match="Invalid branch name"):
                PathValidator.sanitize_branch_name(branch)

    def test_sanitize_branch_name_empty(self):
        """Test that empty branch name is rejected"""
        with pytest.raises(ValueError, match="cannot be empty"):
            PathValidator.sanitize_branch_name("")

    def test_sanitize_branch_name_too_long(self):
        """Test that branch name exceeding max length is rejected"""
        long_branch = "branch/" + "x" * 200

        with pytest.raises(ValueError, match="too long"):
            PathValidator.sanitize_branch_name(long_branch, max_length=100)

    def test_sanitize_branch_name_with_double_dot(self):
        """Test that branch name with .. is rejected"""
        with pytest.raises(ValueError, match="Invalid branch name pattern"):
            PathValidator.sanitize_branch_name("feature/../etc")

    def test_sanitize_branch_name_starting_with_slash(self):
        """Test that branch name starting with / is rejected"""
        with pytest.raises(ValueError, match="Invalid branch name pattern"):
            PathValidator.sanitize_branch_name("/etc/passwd")

    def test_sanitize_file_pattern_valid(self):
        """Test sanitization of valid file patterns"""
        valid_patterns = [
            "*.txt",
            "src/**/*.py",
            "tests/**/*.test.js",
            "docs/*.md",
            "**/*.json"
        ]

        for pattern in valid_patterns:
            result = PathValidator.sanitize_file_pattern(pattern)
            assert result == pattern

    def test_sanitize_file_pattern_with_traversal(self):
        """Test that file pattern with traversal is rejected"""
        invalid_patterns = [
            "../../../etc/*",
            "path/../../../etc/*.txt",
            "../../sensitive/*.json"
        ]

        for pattern in invalid_patterns:
            with pytest.raises(ValueError, match="Invalid file pattern"):
                PathValidator.sanitize_file_pattern(pattern)

    def test_sanitize_file_pattern_absolute_path(self):
        """Test that absolute paths in patterns are rejected"""
        with pytest.raises(ValueError, match="Absolute paths not allowed"):
            PathValidator.sanitize_file_pattern("/etc/*.conf")

    def test_sanitize_file_pattern_null_byte(self):
        """Test that pattern with null byte is rejected"""
        with pytest.raises(ValueError, match="null bytes"):
            PathValidator.sanitize_file_pattern("*.txt\x00")

    def test_sanitize_file_pattern_empty(self):
        """Test that empty pattern is rejected"""
        with pytest.raises(ValueError, match="cannot be empty"):
            PathValidator.sanitize_file_pattern("")

    def test_validate_git_argument_valid(self):
        """Test validation of valid git arguments"""
        valid_args = [
            "main",
            "HEAD",
            "origin/main",
            "refs/heads/feature",
            "v1.2.3",
            "develop"
        ]

        for arg in valid_args:
            result = PathValidator.validate_git_argument(arg)
            assert result == arg

    def test_validate_git_argument_semicolon(self):
        """Test that git argument with semicolon is rejected"""
        with pytest.raises(ValueError, match="Invalid characters"):
            PathValidator.validate_git_argument("main; rm -rf /")

    def test_validate_git_argument_ampersand(self):
        """Test that git argument with ampersand is rejected"""
        with pytest.raises(ValueError, match="Invalid characters"):
            PathValidator.validate_git_argument("main && malicious")

    def test_validate_git_argument_pipe(self):
        """Test that git argument with pipe is rejected"""
        with pytest.raises(ValueError, match="Invalid characters"):
            PathValidator.validate_git_argument("main | cat /etc/passwd")

    def test_validate_git_argument_dollar(self):
        """Test that git argument with dollar sign is rejected"""
        with pytest.raises(ValueError, match="Invalid characters"):
            PathValidator.validate_git_argument("main $(whoami)")

    def test_validate_git_argument_backtick(self):
        """Test that git argument with backtick is rejected"""
        with pytest.raises(ValueError, match="Invalid characters"):
            PathValidator.validate_git_argument("main `whoami`")

    def test_validate_git_argument_redirect(self):
        """Test that git argument with redirection is rejected"""
        dangerous_args = [
            "main > output",
            "main < input",
            "main >> append"
        ]

        for arg in dangerous_args:
            with pytest.raises(ValueError, match="Invalid characters"):
                PathValidator.validate_git_argument(arg)

    def test_validate_git_argument_newline(self):
        """Test that git argument with newline is rejected"""
        dangerous_args = [
            "main\nmalicious",
            "main\r\nmalicious",
            "test\rcommand"
        ]

        for arg in dangerous_args:
            with pytest.raises(ValueError, match="Invalid characters"):
                PathValidator.validate_git_argument(arg)

    def test_validate_git_argument_parentheses(self):
        """Test that git argument with parentheses is rejected"""
        dangerous_args = [
            "main (subshell)",
            "(malicious)",
            "test) (attack"
        ]

        for arg in dangerous_args:
            with pytest.raises(ValueError, match="Invalid characters"):
                PathValidator.validate_git_argument(arg)
