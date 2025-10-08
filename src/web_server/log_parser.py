"""
Log Parser for SDLC Framework

Extracts structured information from SDLC process log files including:
- Current phase and agent
- Turn usage and timing data
- Completion status and errors
- Phase and agent breakdowns

Optimized for large files with incremental parsing and tail reading.
"""

import os
import re
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path


# Regex patterns for log markers
PATTERNS = {
    'timestamp': re.compile(r'(\d{4}-\d{2}-\d{2}[T\s]\d{2}:\d{2}:\d{2}(?:\.\d{3})?(?:Z)?)'),
    'phase': re.compile(r'\[PHASE\]\s+(.+)'),
    'agent': re.compile(r'\[AGENT\]\s+(.+)'),
    'timing': re.compile(r'\[TIMING\]\s+agent=(\S+)\s+task="([^"]+)"\s+duration_ms=(\d+)'),
    'turns': re.compile(r'\[TURNS\]\s+used=(\d+)\s+allocated=(\d+)'),
    'complete': re.compile(r'\[COMPLETE\]'),
    'error': re.compile(r'\[ERROR\]\s+(.+)'),
    'status': re.compile(r'\[STATUS\]\s+(.+)'),
}


class LogParser:
    """
    Parses SDLC framework log files and extracts structured data.

    Features:
    - Incremental parsing (only reads new lines)
    - Tail reading for running processes
    - Efficient handling of large files (100MB+)
    - Graceful handling of malformed logs
    """

    def __init__(self, log_path: str):
        """
        Initialize log parser.

        Args:
            log_path: Absolute path to log file
        """
        self.log_path = Path(log_path)
        self.last_position = 0
        self.cached_result: Optional[Dict[str, Any]] = None

    def parse(self, force_full_parse: bool = False) -> Dict[str, Any]:
        """
        Parse log file, only reading new lines since last parse.

        Args:
            force_full_parse: If True, re-parse entire file

        Returns:
            Structured log data dictionary
        """
        if not self.log_path.exists():
            return self._initialize_result()

        try:
            current_size = self.log_path.stat().st_size

            # No new data since last parse
            if not force_full_parse and current_size == self.last_position and self.cached_result:
                return self.cached_result

            # Read new lines only
            with open(self.log_path, 'r', encoding='utf-8', errors='ignore') as f:
                if force_full_parse:
                    self.last_position = 0
                    self.cached_result = None

                f.seek(self.last_position)
                new_lines = f.readlines()
                self.last_position = f.tell()

            # Initialize result if first parse
            if self.cached_result is None:
                self.cached_result = self._initialize_result()

            # Parse new lines and update result
            self._update_result(new_lines)

            return self.cached_result

        except Exception as e:
            # Return cached result or empty result on error
            if self.cached_result:
                return self.cached_result
            return self._initialize_result()

    def parse_file(self, log_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Parse entire log file and return structured data.

        Args:
            log_path: Optional path override (uses instance path if None)

        Returns:
            Structured log data dictionary
        """
        if log_path:
            self.log_path = Path(log_path)
            self.last_position = 0
            self.cached_result = None

        return self.parse(force_full_parse=True)

    def parse_line(self, line: str) -> Optional[Dict[str, Any]]:
        """
        Parse a single log line and extract marker information.

        Args:
            line: Log line to parse

        Returns:
            Dictionary with extracted data or None if no markers found
        """
        extracted = {}

        # Extract timestamp
        timestamp = self._extract_timestamp(line)
        if timestamp:
            extracted['timestamp'] = timestamp

        # Check for phase marker
        if match := PATTERNS['phase'].search(line):
            extracted['phase'] = match.group(1).strip()

        # Check for agent marker
        if match := PATTERNS['agent'].search(line):
            extracted['agent'] = match.group(1).strip()

        # Check for timing data
        if match := PATTERNS['timing'].search(line):
            extracted['timing'] = {
                'agent': match.group(1),
                'task': match.group(2),
                'duration_ms': int(match.group(3))
            }

        # Check for turn usage
        if match := PATTERNS['turns'].search(line):
            extracted['turns'] = {
                'used': int(match.group(1)),
                'allocated': int(match.group(2))
            }

        # Check for completion
        if PATTERNS['complete'].search(line):
            extracted['complete'] = True

        # Check for errors
        if match := PATTERNS['error'].search(line):
            extracted['error'] = match.group(1).strip()

        # Check for status
        if match := PATTERNS['status'].search(line):
            extracted['status_msg'] = match.group(1).strip()

        return extracted if extracted else None

    def get_current_phase(self, log_data: Optional[Dict[str, Any]] = None) -> str:
        """
        Extract current phase from log data.

        Args:
            log_data: Optional log data (uses cached result if None)

        Returns:
            Current phase name or "Unknown"
        """
        data = log_data or self.cached_result or {}
        return data.get('current_phase', 'Unknown')

    def get_status(self, log_data: Optional[Dict[str, Any]] = None) -> str:
        """
        Determine overall status from log data.

        Args:
            log_data: Optional log data (uses cached result if None)

        Returns:
            Status: "running", "complete", "error", or "unknown"
        """
        data = log_data or self.cached_result or {}
        return data.get('status', 'unknown')

    def get_timing_summary(self, log_data: Optional[Dict[str, Any]] = None) -> Dict[str, float]:
        """
        Calculate time spent per phase and agent.

        Args:
            log_data: Optional log data (uses cached result if None)

        Returns:
            Dictionary with timing breakdowns in seconds
        """
        data = log_data or self.cached_result or {}

        summary = {
            'total_elapsed_sec': data.get('elapsed_ms', 0) / 1000.0,
            'phases': {},
            'agents': {}
        }

        # Phase timings
        for phase in data.get('phases', []):
            phase_name = phase.get('name', 'Unknown')
            duration_ms = phase.get('duration_ms', 0)
            summary['phases'][phase_name] = duration_ms / 1000.0

        # Agent timings
        for agent in data.get('agents', []):
            agent_name = agent.get('name', 'Unknown')
            duration_ms = agent.get('total_duration_ms', 0)
            summary['agents'][agent_name] = duration_ms / 1000.0

        return summary

    def _initialize_result(self) -> Dict[str, Any]:
        """Initialize empty result structure."""
        return {
            'current_phase': None,
            'current_agent': None,
            'status': 'unknown',
            'turns_used': 0,
            'turns_allocated': 0,
            'start_time': None,
            'end_time': None,
            'elapsed_ms': 0,
            'agents': [],
            'phases': [],
            'errors': [],
            'last_updated': datetime.utcnow().isoformat() + 'Z'
        }

    def _update_result(self, lines: List[str]) -> None:
        """
        Update cached result with new lines.

        Args:
            lines: New log lines to parse
        """
        for line in lines:
            parsed = self.parse_line(line)
            if not parsed:
                continue

            timestamp = parsed.get('timestamp')

            # Set start time if not set
            if timestamp and not self.cached_result['start_time']:
                self.cached_result['start_time'] = timestamp

            # Update current phase
            if 'phase' in parsed:
                phase_name = parsed['phase']
                self.cached_result['current_phase'] = phase_name
                self._add_phase_transition(phase_name, timestamp)

            # Update current agent
            if 'agent' in parsed:
                self.cached_result['current_agent'] = parsed['agent']

            # Update timing data
            if 'timing' in parsed:
                timing = parsed['timing']
                self._add_agent_timing(
                    timing['agent'],
                    timing['duration_ms'],
                    timing['task']
                )
                self._update_phase_duration(timing['duration_ms'])

            # Update turn usage
            if 'turns' in parsed:
                self.cached_result['turns_used'] = parsed['turns']['used']
                self.cached_result['turns_allocated'] = parsed['turns']['allocated']

            # Update completion status
            if parsed.get('complete'):
                self.cached_result['status'] = 'complete'
                if timestamp:
                    self.cached_result['end_time'] = timestamp

            # Add errors
            if 'error' in parsed:
                self.cached_result['errors'].append({
                    'timestamp': timestamp,
                    'message': parsed['error']
                })
                self.cached_result['status'] = 'error'

        # Calculate elapsed time
        self._calculate_elapsed()

        # Update last_updated timestamp
        self.cached_result['last_updated'] = datetime.utcnow().isoformat() + 'Z'

        # Determine status if still unknown
        if self.cached_result['status'] == 'unknown' and self.cached_result['current_phase']:
            self.cached_result['status'] = 'running'

    def _add_phase_transition(self, phase_name: str, timestamp: Optional[str]) -> None:
        """Add or update phase in phases list."""
        # Check if phase already exists
        for phase in self.cached_result['phases']:
            if phase['name'] == phase_name:
                # Mark as in progress
                phase['in_progress'] = True
                return

        # Add new phase
        self.cached_result['phases'].append({
            'name': phase_name,
            'duration_ms': 0,
            'agent': self.cached_result.get('current_agent'),
            'in_progress': True
        })

    def _update_phase_duration(self, duration_ms: int) -> None:
        """Update duration for current phase."""
        if not self.cached_result['phases']:
            return

        # Update the last (current) phase
        current_phase = self.cached_result['phases'][-1]
        current_phase['duration_ms'] += duration_ms
        current_phase['in_progress'] = False

    def _add_agent_timing(self, agent_name: str, duration_ms: int, task: str) -> None:
        """Add or update agent timing data."""
        # Find existing agent
        for agent in self.cached_result['agents']:
            if agent['name'] == agent_name:
                agent['total_duration_ms'] += duration_ms
                agent['task_count'] += 1
                return

        # Add new agent
        self.cached_result['agents'].append({
            'name': agent_name,
            'total_duration_ms': duration_ms,
            'task_count': 1
        })

    def _calculate_elapsed(self) -> None:
        """Calculate total elapsed time."""
        start = self.cached_result.get('start_time')
        end = self.cached_result.get('end_time')

        if not start:
            self.cached_result['elapsed_ms'] = 0
            return

        try:
            start_dt = self._parse_timestamp(start)
            if end:
                end_dt = self._parse_timestamp(end)
            else:
                end_dt = datetime.utcnow()

            elapsed = (end_dt - start_dt).total_seconds() * 1000
            self.cached_result['elapsed_ms'] = int(elapsed)
        except:
            # If we can't parse timestamps, use sum of phase durations
            self.cached_result['elapsed_ms'] = sum(
                phase.get('duration_ms', 0) for phase in self.cached_result['phases']
            )

    def _extract_timestamp(self, line: str) -> Optional[str]:
        """Extract timestamp from log line."""
        match = PATTERNS['timestamp'].search(line)
        if match:
            return match.group(1)
        return None

    def _parse_timestamp(self, timestamp_str: str) -> datetime:
        """Parse timestamp string to datetime object."""
        # Try ISO format with Z
        if timestamp_str.endswith('Z'):
            timestamp_str = timestamp_str[:-1]

        # Try various formats
        formats = [
            '%Y-%m-%dT%H:%M:%S.%f',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%d %H:%M:%S.%f',
            '%Y-%m-%d %H:%M:%S',
        ]

        for fmt in formats:
            try:
                return datetime.strptime(timestamp_str, fmt)
            except ValueError:
                continue

        # Fallback to now
        return datetime.utcnow()


def read_log_tail(log_path: str, lines: int = 1000) -> List[str]:
    """
    Read last N lines from log file efficiently.

    Uses reverse seeking to avoid reading entire file.

    Args:
        log_path: Path to log file
        lines: Number of lines to read from end

    Returns:
        List of last N lines
    """
    path = Path(log_path)
    if not path.exists():
        return []

    try:
        with open(path, 'rb') as f:
            # Seek to end
            f.seek(0, os.SEEK_END)
            file_size = f.tell()

            if file_size == 0:
                return []

            # Estimate bytes per line (~200 bytes average)
            buffer_size = lines * 200
            if buffer_size > file_size:
                buffer_size = file_size

            # Seek back from end
            f.seek(max(0, file_size - buffer_size))

            # Read and decode
            content = f.read().decode('utf-8', errors='ignore')
            all_lines = content.splitlines()

            # Return last N lines
            return all_lines[-lines:] if len(all_lines) > lines else all_lines

    except Exception:
        return []


def parse_log_file(log_path: str) -> Dict[str, Any]:
    """
    Convenience function to parse a log file.

    Args:
        log_path: Path to log file

    Returns:
        Structured log data dictionary
    """
    parser = LogParser(log_path)
    return parser.parse_file()
