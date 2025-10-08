"""
Unit Tests - Input Sanitizer

Comprehensive unit tests for the InputSanitizer utility class.
"""
import pytest
from src.utils.input_sanitizer import InputSanitizer


@pytest.mark.unit
class TestInputSanitizer:
    """Unit tests for InputSanitizer class"""

    def test_sanitize_string_valid(self):
        """Test sanitization of valid strings"""
        result = InputSanitizer.sanitize_string("Hello World!")
        assert result == "Hello World!"

    def test_sanitize_string_null_byte(self):
        """Test that string with null byte is rejected"""
        with pytest.raises(ValueError, match="null bytes"):
            InputSanitizer.sanitize_string("test\x00string")

    def test_sanitize_string_max_length(self):
        """Test that string exceeding max length is rejected"""
        long_string = "A" * 200000

        with pytest.raises(ValueError, match="too long"):
            InputSanitizer.sanitize_string(long_string, max_length=1000)

    def test_sanitize_string_no_newlines(self):
        """Test that newlines are rejected when allow_newlines=False"""
        with pytest.raises(ValueError, match="newline"):
            InputSanitizer.sanitize_string("test\nstring", allow_newlines=False)

    def test_sanitize_string_with_newlines(self):
        """Test that newlines are allowed when allow_newlines=True"""
        result = InputSanitizer.sanitize_string("line1\nline2", allow_newlines=True)
        assert result == "line1\nline2"

    def test_sanitize_string_control_characters_removed(self):
        """Test that control characters are removed"""
        # Bell, vertical tab, form feed
        input_str = "test\x07string\x0bwith\x0ccontrols"
        result = InputSanitizer.sanitize_string(input_str, allow_newlines=False)
        # Control chars should be removed
        assert "\x07" not in result
        assert "\x0b" not in result
        assert "\x0c" not in result

    def test_validate_content_safety_null_byte(self):
        """Test that content with null byte is rejected"""
        with pytest.raises(ValueError, match="Binary content"):
            InputSanitizer.validate_content_safety("test\x00content")

    def test_validate_content_safety_too_large(self):
        """Test that content exceeding max size is rejected"""
        large_content = "X" * 20_000_000  # 20MB

        with pytest.raises(ValueError, match="too large"):
            InputSanitizer.validate_content_safety(large_content, max_size=1_000_000)

    def test_validate_content_safety_line_too_long(self):
        """Test that line exceeding max length is rejected"""
        long_line = "A" * 15000
        content = f"normal line\n{long_line}\nanother normal line"

        with pytest.raises(ValueError, match="exceeds maximum length"):
            InputSanitizer.validate_content_safety(content, max_line_length=10000)

    def test_validate_content_safety_valid(self):
        """Test that valid content passes validation"""
        content = "Line 1\nLine 2\nLine 3\n"
        # Should not raise
        InputSanitizer.validate_content_safety(content)

    def test_sanitize_email_valid(self):
        """Test sanitization of valid email addresses"""
        valid_emails = [
            "user@example.com",
            "test.user@domain.co.uk",
            "user+tag@example.com",
            "123@numbers.com"
        ]

        for email in valid_emails:
            result = InputSanitizer.sanitize_email(email)
            assert "@" in result
            assert "." in result

    def test_sanitize_email_invalid(self):
        """Test that invalid emails are rejected"""
        invalid_emails = [
            "notanemail",
            "@nodomain.com",
            "user@",
            "user @space.com",
            "user@domain",  # No TLD
            "user..double@domain.com"
        ]

        for email in invalid_emails:
            with pytest.raises(ValueError, match="Invalid email"):
                InputSanitizer.sanitize_email(email)

    def test_sanitize_email_too_long(self):
        """Test that email exceeding max length is rejected"""
        long_email = "a" * 300 + "@example.com"

        with pytest.raises(ValueError, match="too long"):
            InputSanitizer.sanitize_email(long_email)

    def test_sanitize_email_lowercase(self):
        """Test that email is converted to lowercase"""
        result = InputSanitizer.sanitize_email("User@Example.COM")
        assert result == "user@example.com"

    def test_sanitize_url_valid(self):
        """Test sanitization of valid URLs"""
        valid_urls = [
            "https://example.com",
            "http://test.example.org",
            "https://example.com/path/to/resource",
            "https://example.com:8080/api"
        ]

        for url in valid_urls:
            result = InputSanitizer.sanitize_url(url)
            assert "://" in result

    def test_sanitize_url_invalid_scheme(self):
        """Test that URLs with invalid schemes are rejected"""
        invalid_urls = [
            "file:///etc/passwd",
            "javascript:alert('xss')",
            "data:text/html,<script>alert(1)</script>",
            "ftp://example.com"
        ]

        for url in invalid_urls:
            with pytest.raises(ValueError, match="not allowed"):
                InputSanitizer.sanitize_url(url)

    def test_sanitize_url_missing_scheme(self):
        """Test that URL without scheme is rejected"""
        with pytest.raises(ValueError, match="missing scheme"):
            InputSanitizer.sanitize_url("example.com/path")

    def test_sanitize_url_too_long(self):
        """Test that URL exceeding max length is rejected"""
        long_url = "https://example.com/" + "a" * 3000

        with pytest.raises(ValueError, match="too long"):
            InputSanitizer.sanitize_url(long_url)

    def test_sanitize_url_dangerous_chars(self):
        """Test that URLs with dangerous characters are rejected"""
        dangerous_urls = [
            "https://example.com/path with spaces",
            "https://example.com/path\nwith\nnewlines",
            "https://example.com/<script>",
            'https://example.com/"quotes"',
            "https://example.com/\\backslash"
        ]

        for url in dangerous_urls:
            with pytest.raises(ValueError, match="dangerous character"):
                InputSanitizer.sanitize_url(url)

    def test_sanitize_issue_number_valid(self):
        """Test sanitization of valid issue numbers"""
        valid_numbers = [
            "123",
            "001",
            "ISSUE-456",
            "bug-789",
            "feature-123"
        ]

        for number in valid_numbers:
            result = InputSanitizer.sanitize_issue_number(number)
            assert result == number

    def test_sanitize_issue_number_invalid(self):
        """Test that invalid issue numbers are rejected"""
        invalid_numbers = [
            "001; rm -rf /",
            "123 with spaces",
            "issue@special",
            "bug#123",
            "$(whoami)"
        ]

        for number in invalid_numbers:
            with pytest.raises(ValueError, match="Invalid issue number"):
                InputSanitizer.sanitize_issue_number(number)

    def test_sanitize_issue_number_empty(self):
        """Test that empty issue number is rejected"""
        with pytest.raises(ValueError, match="cannot be empty"):
            InputSanitizer.sanitize_issue_number("")

    def test_sanitize_issue_number_too_long(self):
        """Test that issue number exceeding max length is rejected"""
        long_number = "ISSUE-" + "1" * 100

        with pytest.raises(ValueError, match="too long"):
            InputSanitizer.sanitize_issue_number(long_number)

    def test_sanitize_description_valid(self):
        """Test sanitization of valid descriptions"""
        valid_descriptions = [
            "Add new feature",
            "Fix bug in authentication",
            "Update documentation"
        ]

        for desc in valid_descriptions:
            result = InputSanitizer.sanitize_description(desc)
            assert isinstance(result, str)
            assert len(result) > 0

    def test_sanitize_description_special_chars_converted(self):
        """Test that special characters are converted to hyphens"""
        result = InputSanitizer.sanitize_description("Add New Feature!")
        # Should be lowercase with hyphens
        assert result == "add-new-feature"

    def test_sanitize_description_consecutive_hyphens_removed(self):
        """Test that consecutive hyphens are collapsed"""
        result = InputSanitizer.sanitize_description("test---multiple---hyphens")
        assert "---" not in result

    def test_sanitize_description_empty(self):
        """Test that empty description is rejected"""
        with pytest.raises(ValueError, match="cannot be empty"):
            InputSanitizer.sanitize_description("")

    def test_sanitize_description_too_long(self):
        """Test that description is truncated if too long"""
        long_desc = "A" * 300
        result = InputSanitizer.sanitize_description(long_desc, max_length=50)
        assert len(result) <= 50

    def test_sanitize_commit_message_valid(self):
        """Test sanitization of valid commit messages"""
        valid_messages = [
            "Fix: authentication bug",
            "Feature: add new API endpoint",
            "Docs: update README",
            "Multi-line\ncommit\nmessage"
        ]

        for msg in valid_messages:
            result = InputSanitizer.sanitize_commit_message(msg)
            assert isinstance(result, str)

    def test_sanitize_commit_message_null_byte(self):
        """Test that commit message with null byte is rejected"""
        with pytest.raises(ValueError, match="null bytes"):
            InputSanitizer.sanitize_commit_message("test\x00message")

    def test_sanitize_commit_message_too_long(self):
        """Test that commit message exceeding max length is rejected"""
        long_msg = "A" * 15000

        with pytest.raises(ValueError, match="too long"):
            InputSanitizer.sanitize_commit_message(long_msg)

    def test_sanitize_commit_message_empty(self):
        """Test that empty commit message is rejected"""
        with pytest.raises(ValueError, match="cannot be empty"):
            InputSanitizer.sanitize_commit_message("")

    def test_safe_regex_search_valid(self):
        """Test safe regex search with valid patterns"""
        result = InputSanitizer.safe_regex_search(r'\d+', 'test123')
        assert result is not None
        assert result.group() == '123'

    def test_safe_regex_search_too_complex(self):
        """Test that overly complex regex patterns are rejected"""
        # Pattern with many quantifiers (potential ReDoS)
        complex_pattern = r'a*b*c*d*e*f*g*h*i*j*k*l*m*n*o*p*'

        with pytest.raises(ValueError, match="too complex"):
            InputSanitizer.safe_regex_search(complex_pattern, "test")

    def test_safe_regex_search_nested_quantifiers(self):
        """Test that nested quantifiers are rejected"""
        nested_pattern = r'.*.+'

        with pytest.raises(ValueError, match="nested quantifiers"):
            InputSanitizer.safe_regex_search(nested_pattern, "test")

    def test_safe_regex_search_invalid_pattern(self):
        """Test that invalid regex patterns are rejected"""
        with pytest.raises(ValueError, match="Invalid regex"):
            InputSanitizer.safe_regex_search(r'[invalid', "test")

    def test_validate_json_structure_valid(self):
        """Test validation of valid JSON structures"""
        data = {
            "key1": "value1",
            "key2": 42,
            "key3": ["a", "b", "c"]
        }

        # Should not raise
        InputSanitizer.validate_json_structure(
            data,
            required_keys=["key1"],
            allowed_keys=["key1", "key2", "key3", "extra"]
        )

    def test_validate_json_structure_not_dict(self):
        """Test that non-dictionary is rejected"""
        with pytest.raises(ValueError, match="Expected dictionary"):
            InputSanitizer.validate_json_structure(["not", "a", "dict"])

    def test_validate_json_structure_missing_required(self):
        """Test that missing required keys are detected"""
        data = {"key1": "value1"}

        with pytest.raises(ValueError, match="Missing required keys"):
            InputSanitizer.validate_json_structure(
                data,
                required_keys=["key1", "key2"]
            )

    def test_validate_json_structure_unexpected_keys(self):
        """Test that unexpected keys are detected"""
        data = {
            "key1": "value1",
            "unexpected": "value"
        }

        with pytest.raises(ValueError, match="Unexpected keys"):
            InputSanitizer.validate_json_structure(
                data,
                allowed_keys=["key1", "key2"]
            )
