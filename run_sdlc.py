#!/usr/bin/env python3
"""
SDLC Process Entry Point

This script is the entry point for running SDLC processes.
It supports both daemon mode (stdout logging) and non-daemon mode (file logging).

Usage:
    # Daemon mode (stdout logging for web server)
    python run_sdlc.py --project-path /path/to/project --daemon

    # Non-daemon mode (file logging for CLI)
    python run_sdlc.py --project-path /path/to/project
"""

import sys
import os
import asyncio
import argparse
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.orchestrator import SDLCOrchestrator


def setup_logging(daemon_mode: bool = False) -> logging.Logger:
    """
    Configure logging based on execution mode.

    Args:
        daemon_mode: If True, log to stdout. If False, log to files.

    Returns:
        Configured logger instance
    """
    # Get root logger
    root_logger = logging.getLogger()

    # Remove any existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    # Set level
    root_logger.setLevel(logging.INFO)

    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    if daemon_mode:
        # Daemon mode: write to stdout for subprocess capture
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(formatter)
        root_logger.addHandler(handler)

        # Force flush after every log
        handler.flush()

        logger = logging.getLogger(__name__)
        logger.info("Daemon mode enabled - logging to stdout")

    else:
        # Non-daemon mode: write to files
        log_dir = Path(__file__).parent / "logs"
        log_dir.mkdir(exist_ok=True)

        # File handler
        log_file = log_dir / "SDLCManager.log"
        handler = logging.FileHandler(log_file)
        handler.setFormatter(formatter)
        root_logger.addHandler(handler)

        # Also add console handler for non-daemon mode
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)

        logger = logging.getLogger(__name__)
        logger.info(f"File logging enabled - writing to {log_file}")

    return logging.getLogger(__name__)


async def main():
    """Main entry point for SDLC process."""

    parser = argparse.ArgumentParser(
        description="Run SDLC process for a project"
    )

    parser.add_argument(
        '--project-path',
        required=True,
        help='Absolute path to the project directory'
    )

    parser.add_argument(
        '--max-turns',
        type=int,
        default=50,
        help='Maximum conversation turns (default: 50)'
    )

    parser.add_argument(
        '--daemon',
        action='store_true',
        help='Run in daemon mode with stdout logging'
    )

    parser.add_argument(
        '--git',
        action='store_true',
        help='Enable Git integration'
    )

    args = parser.parse_args()

    # Setup logging based on mode
    logger = setup_logging(daemon_mode=args.daemon)

    logger.info("="*80)
    logger.info("SDLC Process Starting")
    logger.info("="*80)
    logger.info(f"Project Path: {args.project_path}")
    logger.info(f"Max Turns: {args.max_turns}")
    logger.info(f"Git Enabled: {args.git}")
    logger.info(f"Daemon Mode: {args.daemon}")
    logger.info("")

    # Validate project path
    project_path = Path(args.project_path)
    if not project_path.exists():
        logger.error(f"Project path does not exist: {args.project_path}")
        return 1

    if not project_path.is_dir():
        logger.error(f"Project path is not a directory: {args.project_path}")
        return 1

    # Get API key from environment
    api_key = os.environ.get('ANTHROPIC_API_KEY')
    if not api_key:
        logger.error("ANTHROPIC_API_KEY environment variable not set")
        return 1

    try:
        # Initialize orchestrator
        logger.info("Initializing SDLC Orchestrator...")
        orchestrator = SDLCOrchestrator(
            target_dir=str(project_path),
            use_git=args.git,
            max_turns=args.max_turns,
            anthropic_api_key=api_key
        )

        # Find requirements file
        requirements_dir = project_path / "requirements"
        if not requirements_dir.exists():
            logger.error(f"Requirements directory not found: {requirements_dir}")
            return 1

        # Get the first requirements file
        req_files = list(requirements_dir.glob("*.txt"))
        if not req_files:
            logger.error(f"No requirements files found in {requirements_dir}")
            return 1

        # Extract issue number from filename (e.g., "3.txt" -> "3")
        req_file = req_files[0]
        issue_number = req_file.stem

        logger.info(f"Processing issue #{issue_number} from {req_file.name}")
        logger.info("")

        # Run SDLC
        await orchestrator.run_sdlc(issue_number)

        logger.info("")
        logger.info("="*80)
        logger.info("SDLC Process Completed Successfully")
        logger.info("="*80)

        return 0

    except KeyboardInterrupt:
        logger.warning("")
        logger.warning("Process interrupted by user")
        return 130

    except Exception as e:
        logger.error("")
        logger.error("="*80)
        logger.error("SDLC Process Failed")
        logger.error("="*80)
        logger.error(f"Error: {str(e)}")

        # Log full traceback in daemon mode for debugging
        if args.daemon:
            import traceback
            logger.error("Traceback:")
            logger.error(traceback.format_exc())

        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
