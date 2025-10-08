"""
Logging Configuration for SDLC Framework

Provides structured logging setup with file rotation and console output.
Configures logging format compatible with log parser.
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from logging.handlers import RotatingFileHandler
from typing import Optional


class StructuredFormatter(logging.Formatter):
    """
    Custom formatter that outputs logs in structured format parseable by LogParser.

    Format: TIMESTAMP [LEVEL] message
    Example: 2025-10-08 10:30:00.123 [INFO] Starting process
    """

    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record with timestamp and level.

        Args:
            record: Log record to format

        Returns:
            Formatted log string
        """
        # Create timestamp
        dt = datetime.fromtimestamp(record.created)
        timestamp = dt.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]  # Millisecond precision

        # Format message
        message = super().format(record)

        # Return structured format
        return f"{timestamp} [{record.levelname}] {message}"


def setup_logging(
    log_file: Optional[str] = None,
    console: bool = True,
    level: str = 'INFO',
    max_bytes: int = 10 * 1024 * 1024,  # 10MB
    backup_count: int = 5
) -> logging.Logger:
    """
    Configure structured logging for SDLC framework.

    Args:
        log_file: Path to log file (None = no file logging)
        console: Whether to log to console
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        max_bytes: Maximum log file size before rotation
        backup_count: Number of backup files to keep

    Returns:
        Configured logger instance
    """
    # Create logger
    logger = logging.getLogger('sdlc')
    logger.setLevel(getattr(logging, level.upper()))

    # Remove existing handlers
    logger.handlers.clear()

    # Create formatter
    formatter = StructuredFormatter('%(message)s')

    # Add file handler with rotation
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(getattr(logging, level.upper()))
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    # Add console handler
    if console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, level.upper()))
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    return logger


def log_marker(logger: logging.Logger, marker: str, content: str) -> None:
    """
    Log a structured marker that the log parser can understand.

    Args:
        logger: Logger instance
        marker: Marker type (PHASE, AGENT, TIMING, TURNS, etc.)
        content: Marker content
    """
    logger.info(f"[{marker}] {content}")


def log_phase(logger: logging.Logger, phase_name: str) -> None:
    """
    Log a phase transition.

    Args:
        logger: Logger instance
        phase_name: Name of the phase
    """
    log_marker(logger, 'PHASE', phase_name)


def log_agent(logger: logging.Logger, agent_name: str) -> None:
    """
    Log an agent starting work.

    Args:
        logger: Logger instance
        agent_name: Name of the agent
    """
    log_marker(logger, 'AGENT', agent_name)


def log_timing(logger: logging.Logger, agent: str, task: str, duration_ms: int) -> None:
    """
    Log timing information for a completed task.

    Args:
        logger: Logger instance
        agent: Agent name
        task: Task description
        duration_ms: Duration in milliseconds
    """
    log_marker(logger, 'TIMING', f'agent={agent} task="{task}" duration_ms={duration_ms}')


def log_turns(logger: logging.Logger, used: int, allocated: int) -> None:
    """
    Log turn usage information.

    Args:
        logger: Logger instance
        used: Number of turns used
        allocated: Number of turns allocated
    """
    log_marker(logger, 'TURNS', f'used={used} allocated={allocated}')


def log_complete(logger: logging.Logger, message: str = 'SDLC finished successfully') -> None:
    """
    Log completion marker.

    Args:
        logger: Logger instance
        message: Completion message
    """
    log_marker(logger, 'COMPLETE', message)


def log_error_marker(logger: logging.Logger, error_message: str) -> None:
    """
    Log error marker (in addition to regular error logging).

    Args:
        logger: Logger instance
        error_message: Error description
    """
    log_marker(logger, 'ERROR', error_message)


def log_status(logger: logging.Logger, status_message: str) -> None:
    """
    Log general status update.

    Args:
        logger: Logger instance
        status_message: Status description
    """
    log_marker(logger, 'STATUS', status_message)


class TimingContext:
    """
    Context manager for timing code blocks and logging results.

    Usage:
        with TimingContext(logger, 'Tanya', 'Create PRD'):
            # Code to time
            create_prd()
    """

    def __init__(self, logger: logging.Logger, agent: str, task: str):
        """
        Initialize timing context.

        Args:
            logger: Logger instance
            agent: Agent name
            task: Task description
        """
        self.logger = logger
        self.agent = agent
        self.task = task
        self.start_time = None

    def __enter__(self):
        """Start timing."""
        import time
        self.start_time = time.time()
        log_agent(self.logger, self.agent)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """End timing and log result."""
        import time
        if self.start_time:
            duration_ms = int((time.time() - self.start_time) * 1000)
            log_timing(self.logger, self.agent, self.task, duration_ms)


def get_default_logger() -> logging.Logger:
    """
    Get default SDLC logger instance.

    Returns:
        Logger configured for console output
    """
    return setup_logging(console=True, level='INFO')
