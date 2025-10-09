"""
Security utilities for SDLC Framework web server.

This module provides security validation and authentication utilities:
- Path validation (prevent path traversal)
- Input validation
- API key authentication
- Security headers
"""

import os
import re
import hashlib
import secrets
from pathlib import Path
from typing import Optional
from functools import wraps
from flask import request, jsonify
import logging

logger = logging.getLogger(__name__)


class PathValidator:
    """Validates file paths to prevent path traversal attacks."""

    def __init__(self, allowed_directory: str):
        """
        Initialize path validator.

        Args:
            allowed_directory: Base directory for allowed paths
        """
        self.allowed_dir = Path(allowed_directory).resolve()

    def validate_log_path(self, log_path: str) -> Path:
        """
        Validate log path is within allowed directory.

        Args:
            log_path: Path to validate

        Returns:
            Validated Path object

        Raises:
            ValueError: If path is invalid or unsafe
        """
        if not log_path:
            raise ValueError("Log path is empty")

        # Resolve to absolute path
        try:
            real_path = Path(log_path).resolve()
        except Exception as e:
            raise ValueError(f"Invalid log path: {e}")

        # Check path is under allowed directory
        try:
            real_path.relative_to(self.allowed_dir)
        except ValueError:
            raise ValueError("Log path outside allowed directory")

        # Verify file exists and is a regular file
        if not real_path.exists():
            raise ValueError("Log file does not exist")

        if not real_path.is_file():
            raise ValueError("Log path is not a file")

        # Additional: Check file extension
        if real_path.suffix not in ['.log', '.txt']:
            raise ValueError("Invalid log file extension")

        return real_path


class InputValidator:
    """Validates user input to prevent injection attacks."""

    @staticmethod
    def validate_project_id(value: str) -> str:
        """
        Validate project ID (UUID format).

        Args:
            value: Project ID to validate

        Returns:
            Validated project ID

        Raises:
            ValueError: If project ID is invalid
        """
        if not isinstance(value, str):
            raise ValueError("Project ID must be a string")

        # UUID format validation
        uuid_pattern = re.compile(
            r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',
            re.IGNORECASE
        )
        if not uuid_pattern.match(value):
            raise ValueError("Invalid project ID format")

        return value

    @staticmethod
    def validate_max_turns(value: int) -> int:
        """
        Validate max_turns parameter.

        Args:
            value: Max turns value to validate

        Returns:
            Validated max_turns value

        Raises:
            ValueError: If value is invalid
        """
        try:
            turns = int(value)
        except (TypeError, ValueError):
            raise ValueError("max_turns must be an integer")

        if turns < 1 or turns > 1000:
            raise ValueError("max_turns must be between 1 and 1000")

        return turns


class APIKeyAuth:
    """Simple API key authentication."""

    def __init__(self):
        """Initialize API key authentication."""
        self.api_keys = self._load_api_keys()

    def _load_api_keys(self) -> set:
        """
        Load API keys from environment.

        Returns:
            Set of hashed API keys

        Raises:
            RuntimeError: If no API key is configured
        """
        key = os.environ.get('SDLC_API_KEY')
        if not key:
            logger.warning("No SDLC_API_KEY set - API authentication disabled")
            return set()

        # Store hashed keys for comparison
        hashed = hashlib.sha256(key.encode()).hexdigest()
        return {hashed}

    def validate_api_key(self, provided_key: str) -> bool:
        """
        Validate provided API key.

        Args:
            provided_key: API key to validate

        Returns:
            True if valid, False otherwise
        """
        if not self.api_keys:
            # No keys configured - allow access (development mode)
            return True

        if not provided_key:
            return False

        hashed = hashlib.sha256(provided_key.encode()).hexdigest()
        return hashed in self.api_keys

    @staticmethod
    def generate_api_key() -> str:
        """
        Generate a secure API key.

        Returns:
            Secure random API key
        """
        return secrets.token_urlsafe(32)


def require_auth(f):
    """
    Decorator to require API key authentication.

    Usage:
        @app.route('/api/protected')
        @require_auth
        def protected_endpoint():
            return jsonify({'data': 'secret'})
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Get API key from header
        api_key = request.headers.get('X-API-Key')

        # Initialize auth if not already done
        if not hasattr(require_auth, 'auth'):
            require_auth.auth = APIKeyAuth()

        if not require_auth.auth.validate_api_key(api_key):
            logger.warning(
                f"Unauthorized access attempt to {request.path} from {request.remote_addr}"
            )
            return jsonify({'error': 'Unauthorized'}), 401

        # Log successful auth
        logger.debug(f"Authenticated request to {request.path}")

        return f(*args, **kwargs)
    return decorated_function


def add_security_headers(response):
    """
    Add security headers to response.

    Args:
        response: Flask response object

    Returns:
        Response with security headers added
    """
    # Content Security Policy
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        "script-src 'self' https://cdn.tailwindcss.com; "
        "style-src 'self' 'unsafe-inline' https://cdn.tailwindcss.com; "
        "img-src 'self' data:; "
        "font-src 'self'; "
        "connect-src 'self'; "
        "frame-ancestors 'none';"
    )

    # Prevent MIME type sniffing
    response.headers['X-Content-Type-Options'] = 'nosniff'

    # Prevent clickjacking
    response.headers['X-Frame-Options'] = 'DENY'

    # XSS protection
    response.headers['X-XSS-Protection'] = '1; mode=block'

    # HSTS (if HTTPS)
    if request.is_secure:
        response.headers['Strict-Transport-Security'] = (
            'max-age=31536000; includeSubDomains; preload'
        )

    # Referrer policy
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'

    # Permissions policy
    response.headers['Permissions-Policy'] = (
        'geolocation=(), microphone=(), camera=()'
    )

    return response
