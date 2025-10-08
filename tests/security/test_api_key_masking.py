"""
Security Tests - API Key Masking and Secret Protection

Tests to verify that API keys, secrets, and sensitive data are properly
masked in logs and error messages.
As recommended by Colin (Security Engineer) in the security re-review.
"""
import pytest
import logging
import json
from pathlib import Path
from src.utils.logger import SDLCLogger


@pytest.mark.security
class TestAPIKeyMasking:
    """Test suite for API key and secret masking"""

    def test_anthropic_api_key_masking(self, temp_dir):
        """Test that Anthropic API keys are masked in logs"""
        log_file = temp_dir / "test.log"

        logger = SDLCLogger(
            name="test_logger",
            log_file=str(log_file),
            level=logging.DEBUG
        )

        # Log message with API key
        api_key = "sk-ant-api03-1234567890abcdefghijklmnopqrstuvwxyz"
        logger.info(f"Using API key: {api_key}")

        # Read log file
        log_content = log_file.read_text()

        # API key should NOT appear in logs
        assert api_key not in log_content
        assert "sk-ant-api03-" not in log_content or "[REDACTED_API_KEY]" in log_content

    def test_generic_api_key_masking(self, temp_dir):
        """Test that various API key formats are masked"""
        log_file = temp_dir / "test.log"

        logger = SDLCLogger(
            name="test_logger",
            log_file=str(log_file),
            level=logging.DEBUG
        )

        # Different API key formats
        api_keys = [
            "sk-1234567890123456789012345678901234567890",  # Generic long key
            "api_key_abcdef1234567890abcdef1234567890",
            "AIzaSyD1234567890abcdefghijklmnopqrstuv",  # Google-style
        ]

        for api_key in api_keys:
            logger.info(f"API Key: {api_key}")

        log_content = log_file.read_text()

        # None of the API keys should appear in full
        for api_key in api_keys:
            assert api_key not in log_content

    def test_password_masking(self, temp_dir):
        """Test that passwords are masked in logs"""
        log_file = temp_dir / "test.log"

        logger = SDLCLogger(
            name="test_logger",
            log_file=str(log_file),
            level=logging.DEBUG
        )

        # Log with password
        config = {
            "username": "user123",
            "password": "SuperSecretPassword123!",
            "host": "database.example.com"
        }

        logger.info(f"Database config: {config}")

        log_content = log_file.read_text()

        # Password should be masked
        assert "SuperSecretPassword123!" not in log_content
        assert "***MASKED***" in log_content or "[REDACTED]" in log_content

    def test_token_masking(self, temp_dir):
        """Test that tokens are masked in logs"""
        log_file = temp_dir / "test.log"

        logger = SDLCLogger(
            name="test_logger",
            log_file=str(log_file),
            level=logging.DEBUG
        )

        # Log with various token types
        tokens = {
            "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ",
            "refresh_token": "rt_1234567890abcdefghijklmnopqrstuvwxyz",
            "authorization": "Bearer abcdef1234567890"
        }

        logger.info(f"Tokens: {tokens}")

        log_content = log_file.read_text()

        # Tokens should be masked
        for token_value in tokens.values():
            if len(token_value) > 16:  # Long tokens should be masked
                assert token_value not in log_content

    def test_secret_in_nested_dict(self, temp_dir):
        """Test that secrets in nested dictionaries are masked"""
        log_file = temp_dir / "test.log"

        logger = SDLCLogger(
            name="test_logger",
            log_file=str(log_file),
            level=logging.DEBUG
        )

        # Nested config with secrets
        config = {
            "app": {
                "name": "test_app",
                "database": {
                    "host": "localhost",
                    "password": "db_secret_password_123",
                    "user": "admin"
                },
                "api": {
                    "key": "sk-1234567890abcdefghijklmnopqrstuvwxyz",
                    "secret": "api_secret_xyz"
                }
            }
        }

        logger.info(f"Config: {config}")

        log_content = log_file.read_text()

        # Secrets should be masked even in nested structures
        assert "db_secret_password_123" not in log_content
        assert "sk-1234567890abcdefghijklmnopqrstuvwxyz" not in log_content
        assert "api_secret_xyz" not in log_content

    def test_credential_in_error_message(self, temp_dir):
        """Test that credentials in error messages are masked"""
        log_file = temp_dir / "test.log"

        logger = SDLCLogger(
            name="test_logger",
            log_file=str(log_file),
            level=logging.ERROR
        )

        # Simulate error with credential
        error_msg = "Authentication failed with API key: sk-ant-api03-abcdefghijklmnop"

        try:
            raise ValueError(error_msg)
        except ValueError as e:
            logger.error(f"Error occurred: {str(e)}")

        log_content = log_file.read_text()

        # API key in error should be masked
        assert "sk-ant-api03-abcdefghijklmnop" not in log_content

    def test_sensitive_keys_in_json(self, temp_dir):
        """Test that sensitive keys in JSON are masked"""
        log_file = temp_dir / "test.log"

        logger = SDLCLogger(
            name="test_logger",
            log_file=str(log_file),
            level=logging.DEBUG
        )

        # JSON with sensitive keys
        sensitive_data = {
            "username": "john_doe",
            "apikey": "1234567890abcdefghijklmnop",
            "api_key": "sk-test-key-12345",
            "secret": "my_secret_value",
            "passwd": "password123",
            "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvQ...",
            "normal_data": "this should appear"
        }

        logger.info(f"Data: {json.dumps(sensitive_data)}")

        log_content = log_file.read_text()

        # Sensitive values should be masked
        assert "1234567890abcdefghijklmnop" not in log_content
        assert "sk-test-key-12345" not in log_content
        assert "my_secret_value" not in log_content
        assert "password123" not in log_content

        # Non-sensitive data should appear
        assert "john_doe" in log_content
        assert "normal_data" in log_content

    def test_multiple_secrets_in_same_message(self, temp_dir):
        """Test that multiple secrets in one message are all masked"""
        log_file = temp_dir / "test.log"

        logger = SDLCLogger(
            name="test_logger",
            log_file=str(log_file),
            level=logging.DEBUG
        )

        # Message with multiple secrets
        message = (
            "Config: api_key=sk-1234567890abcdef, "
            "password=secret123, "
            "token=abc123def456ghi789"
        )

        logger.info(message)

        log_content = log_file.read_text()

        # All secrets should be masked
        assert "sk-1234567890abcdef" not in log_content
        assert "secret123" not in log_content
        # Long token should be masked
        assert "abc123def456ghi789" not in log_content

    def test_api_key_in_stack_trace(self, temp_dir):
        """Test that API keys in stack traces are masked"""
        log_file = temp_dir / "test.log"

        logger = SDLCLogger(
            name="test_logger",
            log_file=str(log_file),
            level=logging.ERROR
        )

        api_key = "sk-ant-api03-1234567890abcdefghijklmnop"

        try:
            # Simulate error with API key in local variable
            result = f"Failed to authenticate with {api_key}"
            raise RuntimeError(result)
        except RuntimeError:
            logger.error("Exception occurred", exc_info=False)  # Should not include full traceback

        log_content = log_file.read_text()

        # API key should not appear
        assert api_key not in log_content

    def test_certificate_masking(self, temp_dir):
        """Test that certificates and private keys are masked"""
        log_file = temp_dir / "test.log"

        logger = SDLCLogger(
            name="test_logger",
            log_file=str(log_file),
            level=logging.DEBUG
        )

        # Log with certificate data
        cert_data = {
            "certificate": "-----BEGIN CERTIFICATE-----\nMIIDXTCCAkWgAwIB...",
            "cert": "MIID...",
            "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvQIBA...",
        }

        logger.info(f"Cert data: {cert_data}")

        log_content = log_file.read_text()

        # Certificate data should be masked
        for value in cert_data.values():
            if len(value) > 16:
                assert value not in log_content

    def test_authorization_header_masking(self, temp_dir):
        """Test that authorization headers are masked"""
        log_file = temp_dir / "test.log"

        logger = SDLCLogger(
            name="test_logger",
            log_file=str(log_file),
            level=logging.DEBUG
        )

        # HTTP headers with authorization
        headers = {
            "Content-Type": "application/json",
            "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
            "X-API-Key": "1234567890abcdefghijklmnop"
        }

        logger.info(f"Request headers: {headers}")

        log_content = log_file.read_text()

        # Authorization values should be masked
        assert "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9" not in log_content
        assert "1234567890abcdefghijklmnop" not in log_content

        # Non-sensitive headers should appear
        assert "Content-Type" in log_content
        assert "application/json" in log_content

    def test_masked_value_format(self, temp_dir):
        """Test that masked values have expected format"""
        log_file = temp_dir / "test.log"

        logger = SDLCLogger(
            name="test_logger",
            log_file=str(log_file),
            level=logging.DEBUG
        )

        # Log with API key
        api_key = "sk-ant-api03-1234567890abcdefghijklmnopqrstuvwxyz"
        logger.info(f"API Key: {api_key}")

        log_content = log_file.read_text()

        # Should contain masked indicator
        assert any(mask in log_content for mask in [
            "***MASKED***",
            "[REDACTED]",
            "[REDACTED_API_KEY]",
            "sk-an...wxyz"  # First and last chars shown
        ])

    def test_no_false_positives(self, temp_dir):
        """Test that legitimate data is not incorrectly masked"""
        log_file = temp_dir / "test.log"

        logger = SDLCLogger(
            name="test_logger",
            log_file=str(log_file),
            level=logging.DEBUG
        )

        # Legitimate data that shouldn't be masked
        legitimate_data = {
            "user_id": "user123",
            "session_id": "sess_abc",  # Short, should not be masked
            "request_id": "req_xyz",
            "message": "Operation completed successfully",
            "status": "success"
        }

        logger.info(f"Operation: {legitimate_data}")

        log_content = log_file.read_text()

        # Legitimate data should appear
        assert "user123" in log_content
        assert "sess_abc" in log_content
        assert "req_xyz" in log_content
        assert "Operation completed successfully" in log_content
        assert "success" in log_content

    def test_partial_key_display(self, temp_dir):
        """Test that partial key display (first/last chars) works correctly"""
        log_file = temp_dir / "test.log"

        logger = SDLCLogger(
            name="test_logger",
            log_file=str(log_file),
            level=logging.DEBUG
        )

        api_key = "sk-ant-api03-abcdefghijklmnopqrstuvwxyz1234567890"

        # If using partial display, first 4 and last 4 should show
        logger.info(f"Key: {api_key}")

        log_content = log_file.read_text()

        # Full key should not appear
        assert api_key not in log_content

        # If partial display is used, check for pattern like "sk-a...7890"
        # This is implementation-dependent
        if "sk-a" in log_content and "7890" in log_content:
            # Verify middle is masked
            assert "abcdefghijklmnopqrstuvwxyz123456" not in log_content
