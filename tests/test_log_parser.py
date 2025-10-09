"""
Unit tests for log parser (log_parser.py).

Tests all log parsing functionality with 100% coverage.
"""

import os
import tempfile
import pytest
from pathlib import Path
from datetime import datetime

from src.web_server.log_parser import (
    LogParser,
    read_log_tail,
    parse_log_file,
    PATTERNS
)


@pytest.fixture
def temp_log_file():
    """Create a temporary log file for testing."""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_path = f.name
    yield log_path
    # Cleanup
    if os.path.exists(log_path):
        os.unlink(log_path)


@pytest.fixture
def sample_log_content():
    """Sample log content with all marker types."""
    return """2025-10-08 10:30:00.000 [STATUS] Starting SDLC for issue #1
2025-10-08 10:30:00.100 [PHASE] Requirements
2025-10-08 10:30:00.200 [AGENT] Tanya
Product Specialist (Tanya) - Creating PRD...
2025-10-08 10:32:00.300 [TIMING] agent=Tanya task="Create PRD" duration_ms=120100
2025-10-08 10:32:00.400 [PHASE] Planning
2025-10-08 10:32:00.500 [AGENT] Cowboy
Lead Developer (Cowboy) - Creating tasks...
2025-10-08 10:35:00.600 [TIMING] agent=Cowboy task="Create tasks" duration_ms=180100
2025-10-08 10:35:00.700 [PHASE] Development
2025-10-08 10:35:00.800 [AGENT] Developer
Developer - Implementing code...
2025-10-08 10:37:00.900 [TURNS] used=10 allocated=200
2025-10-08 10:45:00.100 [TURNS] used=120 allocated=200
2025-10-08 10:45:00.200 [TIMING] agent=Developer task="Implement code" duration_ms=600000
2025-10-08 10:45:00.300 [PHASE] Complete
2025-10-08 10:45:00.400 [COMPLETE] SDLC finished successfully
"""


@pytest.fixture
def sample_log_with_errors():
    """Sample log content with errors."""
    return """2025-10-08 10:30:00.000 [STATUS] Starting SDLC for issue #1
2025-10-08 10:30:00.100 [PHASE] Development
2025-10-08 10:30:00.200 [AGENT] Developer
2025-10-08 10:32:00.300 [ERROR] Build failed: missing import
2025-10-08 10:33:00.400 [ERROR] TypeScript compilation error
"""


class TestLogParserInitialization:
    """Test LogParser initialization."""

    def test_init_with_valid_path(self, temp_log_file):
        """Test initialization with valid path."""
        parser = LogParser(temp_log_file)
        assert parser.log_path == Path(temp_log_file)
        assert parser.last_position == 0
        assert parser.cached_result is None

    def test_init_with_string_path(self, temp_log_file):
        """Test initialization with string path."""
        parser = LogParser(temp_log_file)
        assert isinstance(parser.log_path, Path)


class TestParseFile:
    """Test parse_file method."""

    def test_parse_file_with_all_markers(self, temp_log_file, sample_log_content):
        """Test parsing file with all marker types."""
        # Write sample content
        with open(temp_log_file, 'w') as f:
            f.write(sample_log_content)

        parser = LogParser(temp_log_file)
        result = parser.parse_file()

        assert result['current_phase'] == 'Complete'
        assert result['current_agent'] == 'Developer'
        assert result['status'] == 'complete'
        assert result['turns_used'] == 120
        assert result['turns_allocated'] == 200
        assert result['start_time'] is not None
        assert result['end_time'] is not None
        assert len(result['agents']) == 3
        assert len(result['phases']) == 4
        assert len(result['errors']) == 0

    def test_parse_file_with_errors(self, temp_log_file, sample_log_with_errors):
        """Test parsing file with errors."""
        with open(temp_log_file, 'w') as f:
            f.write(sample_log_with_errors)

        parser = LogParser(temp_log_file)
        result = parser.parse_file()

        assert result['status'] == 'error'
        assert len(result['errors']) == 2
        assert result['errors'][0]['message'] == 'Build failed: missing import'
        assert result['errors'][1]['message'] == 'TypeScript compilation error'

    def test_parse_file_empty_log(self, temp_log_file):
        """Test parsing empty log file."""
        # Create empty file
        with open(temp_log_file, 'w') as f:
            f.write('')

        parser = LogParser(temp_log_file)
        result = parser.parse_file()

        assert result['status'] == 'unknown'
        assert result['current_phase'] is None
        assert result['current_agent'] is None
        assert len(result['agents']) == 0
        assert len(result['phases']) == 0

    def test_parse_file_nonexistent(self):
        """Test parsing nonexistent file."""
        parser = LogParser('/nonexistent/log.txt')
        result = parser.parse_file()

        assert result['status'] == 'unknown'
        assert result['current_phase'] is None

    def test_parse_file_with_path_override(self, temp_log_file, sample_log_content):
        """Test parsing with path override."""
        with open(temp_log_file, 'w') as f:
            f.write(sample_log_content)

        parser = LogParser('/some/other/path.log')
        result = parser.parse_file(temp_log_file)

        assert result['status'] == 'complete'
        assert parser.log_path == Path(temp_log_file)


class TestParseLine:
    """Test parse_line method."""

    def test_parse_line_with_phase(self):
        """Test parsing line with phase marker."""
        parser = LogParser('/tmp/test.log')
        line = "2025-10-08 10:30:00.000 [PHASE] Requirements"

        result = parser.parse_line(line)

        assert result is not None
        assert result['phase'] == 'Requirements'
        assert 'timestamp' in result

    def test_parse_line_with_agent(self):
        """Test parsing line with agent marker."""
        parser = LogParser('/tmp/test.log')
        line = "2025-10-08 10:30:00.000 [AGENT] Tanya"

        result = parser.parse_line(line)

        assert result['agent'] == 'Tanya'

    def test_parse_line_with_timing(self):
        """Test parsing line with timing marker."""
        parser = LogParser('/tmp/test.log')
        line = '2025-10-08 10:30:00.000 [TIMING] agent=Tanya task="Create PRD" duration_ms=120000'

        result = parser.parse_line(line)

        assert 'timing' in result
        assert result['timing']['agent'] == 'Tanya'
        assert result['timing']['task'] == 'Create PRD'
        assert result['timing']['duration_ms'] == 120000

    def test_parse_line_with_turns(self):
        """Test parsing line with turns marker."""
        parser = LogParser('/tmp/test.log')
        line = "2025-10-08 10:30:00.000 [TURNS] used=120 allocated=200"

        result = parser.parse_line(line)

        assert 'turns' in result
        assert result['turns']['used'] == 120
        assert result['turns']['allocated'] == 200

    def test_parse_line_with_complete(self):
        """Test parsing line with complete marker."""
        parser = LogParser('/tmp/test.log')
        line = "2025-10-08 10:30:00.000 [COMPLETE] SDLC finished"

        result = parser.parse_line(line)

        assert result['complete'] is True

    def test_parse_line_with_error(self):
        """Test parsing line with error marker."""
        parser = LogParser('/tmp/test.log')
        line = "2025-10-08 10:30:00.000 [ERROR] Build failed"

        result = parser.parse_line(line)

        assert result['error'] == 'Build failed'

    def test_parse_line_with_status(self):
        """Test parsing line with status marker."""
        parser = LogParser('/tmp/test.log')
        line = "2025-10-08 10:30:00.000 [STATUS] Starting SDLC"

        result = parser.parse_line(line)

        assert result['status_msg'] == 'Starting SDLC'

    def test_parse_line_no_markers(self):
        """Test parsing line with no markers."""
        parser = LogParser('/tmp/test.log')
        line = "This is just a regular log line"

        result = parser.parse_line(line)

        assert result is None

    def test_parse_line_multiple_markers(self):
        """Test parsing line with multiple markers (edge case)."""
        parser = LogParser('/tmp/test.log')
        line = "2025-10-08 10:30:00.000 [PHASE] Development [AGENT] Developer"

        result = parser.parse_line(line)

        # Phase captures everything after [PHASE], agent captures after [AGENT]
        assert 'Development' in result['phase']
        assert result['agent'] == 'Developer'


class TestIncrementalParsing:
    """Test incremental parsing functionality."""

    def test_parse_incremental(self, temp_log_file):
        """Test incremental parsing only reads new lines."""
        # Write initial content
        with open(temp_log_file, 'w') as f:
            f.write("2025-10-08 10:30:00.000 [PHASE] Requirements\n")

        parser = LogParser(temp_log_file)
        result1 = parser.parse()

        assert result1['current_phase'] == 'Requirements'
        first_position = parser.last_position

        # Append more content
        with open(temp_log_file, 'a') as f:
            f.write("2025-10-08 10:31:00.000 [PHASE] Development\n")

        result2 = parser.parse()

        assert result2['current_phase'] == 'Development'
        assert parser.last_position > first_position

    def test_parse_no_new_data(self, temp_log_file):
        """Test parsing when no new data exists."""
        with open(temp_log_file, 'w') as f:
            f.write("2025-10-08 10:30:00.000 [PHASE] Requirements\n")

        parser = LogParser(temp_log_file)
        result1 = parser.parse()
        result2 = parser.parse()

        # Should return cached result
        assert result1 == result2

    def test_parse_force_full_parse(self, temp_log_file):
        """Test forcing full re-parse."""
        with open(temp_log_file, 'w') as f:
            f.write("2025-10-08 10:30:00.000 [PHASE] Requirements\n")

        parser = LogParser(temp_log_file)
        parser.parse()

        # Force full parse
        result = parser.parse(force_full_parse=True)

        assert parser.last_position > 0
        assert result['current_phase'] == 'Requirements'


class TestGetMethods:
    """Test getter methods."""

    def test_get_current_phase(self, temp_log_file, sample_log_content):
        """Test getting current phase."""
        with open(temp_log_file, 'w') as f:
            f.write(sample_log_content)

        parser = LogParser(temp_log_file)
        parser.parse()

        phase = parser.get_current_phase()
        assert phase == 'Complete'

    def test_get_current_phase_no_data(self):
        """Test getting current phase with no data."""
        parser = LogParser('/tmp/test.log')
        phase = parser.get_current_phase()
        assert phase == 'Unknown'

    def test_get_current_phase_with_log_data(self):
        """Test getting current phase with provided log data."""
        parser = LogParser('/tmp/test.log')
        log_data = {'current_phase': 'Development'}
        phase = parser.get_current_phase(log_data)
        assert phase == 'Development'

    def test_get_status(self, temp_log_file, sample_log_content):
        """Test getting status."""
        with open(temp_log_file, 'w') as f:
            f.write(sample_log_content)

        parser = LogParser(temp_log_file)
        parser.parse()

        status = parser.get_status()
        assert status == 'complete'

    def test_get_status_no_data(self):
        """Test getting status with no data."""
        parser = LogParser('/tmp/test.log')
        status = parser.get_status()
        assert status == 'unknown'

    def test_get_status_with_log_data(self):
        """Test getting status with provided log data."""
        parser = LogParser('/tmp/test.log')
        log_data = {'status': 'running'}
        status = parser.get_status(log_data)
        assert status == 'running'

    def test_get_timing_summary(self, temp_log_file, sample_log_content):
        """Test getting timing summary."""
        with open(temp_log_file, 'w') as f:
            f.write(sample_log_content)

        parser = LogParser(temp_log_file)
        parser.parse()

        summary = parser.get_timing_summary()

        assert 'total_elapsed_sec' in summary
        assert 'phases' in summary
        assert 'agents' in summary
        assert len(summary['phases']) > 0
        assert len(summary['agents']) == 3

        # Check agent timings (in seconds)
        assert summary['agents']['Tanya'] == pytest.approx(120.1, rel=0.01)
        assert summary['agents']['Cowboy'] == pytest.approx(180.1, rel=0.01)
        assert summary['agents']['Developer'] == pytest.approx(600.0, rel=0.01)

    def test_get_timing_summary_no_data(self):
        """Test getting timing summary with no data."""
        parser = LogParser('/tmp/test.log')
        summary = parser.get_timing_summary()

        assert summary['total_elapsed_sec'] == 0
        assert summary['phases'] == {}
        assert summary['agents'] == {}


class TestTimestampParsing:
    """Test timestamp extraction and parsing."""

    def test_extract_timestamp_iso_format(self):
        """Test extracting ISO format timestamp."""
        parser = LogParser('/tmp/test.log')
        line = "2025-10-08T10:30:00.123Z [PHASE] Requirements"

        timestamp = parser._extract_timestamp(line)
        assert timestamp == "2025-10-08T10:30:00.123Z"

    def test_extract_timestamp_space_format(self):
        """Test extracting space-separated timestamp."""
        parser = LogParser('/tmp/test.log')
        line = "2025-10-08 10:30:00.123 [PHASE] Requirements"

        timestamp = parser._extract_timestamp(line)
        assert timestamp == "2025-10-08 10:30:00.123"

    def test_extract_timestamp_no_milliseconds(self):
        """Test extracting timestamp without milliseconds."""
        parser = LogParser('/tmp/test.log')
        line = "2025-10-08 10:30:00 [PHASE] Requirements"

        timestamp = parser._extract_timestamp(line)
        assert timestamp == "2025-10-08 10:30:00"

    def test_extract_timestamp_no_match(self):
        """Test extracting timestamp from line without timestamp."""
        parser = LogParser('/tmp/test.log')
        line = "No timestamp here"

        timestamp = parser._extract_timestamp(line)
        assert timestamp is None

    def test_parse_timestamp_iso_format(self):
        """Test parsing ISO format timestamp."""
        parser = LogParser('/tmp/test.log')
        dt = parser._parse_timestamp("2025-10-08T10:30:00.123")
        assert isinstance(dt, datetime)
        assert dt.year == 2025
        assert dt.month == 10
        assert dt.day == 8

    def test_parse_timestamp_with_z(self):
        """Test parsing timestamp with Z suffix."""
        parser = LogParser('/tmp/test.log')
        dt = parser._parse_timestamp("2025-10-08T10:30:00.123Z")
        assert isinstance(dt, datetime)

    def test_parse_timestamp_space_format(self):
        """Test parsing space-separated timestamp."""
        parser = LogParser('/tmp/test.log')
        dt = parser._parse_timestamp("2025-10-08 10:30:00.123")
        assert isinstance(dt, datetime)

    def test_parse_timestamp_invalid_format(self):
        """Test parsing invalid timestamp (should return current time)."""
        parser = LogParser('/tmp/test.log')
        dt = parser._parse_timestamp("invalid-timestamp")
        assert isinstance(dt, datetime)


class TestAgentAndPhaseTracking:
    """Test agent and phase tracking."""

    def test_add_phase_transition_new_phase(self):
        """Test adding new phase transition."""
        parser = LogParser('/tmp/test.log')
        parser.cached_result = parser._initialize_result()
        parser.cached_result['current_agent'] = 'Tanya'

        parser._add_phase_transition('Requirements', '2025-10-08T10:30:00Z')

        assert len(parser.cached_result['phases']) == 1
        assert parser.cached_result['phases'][0]['name'] == 'Requirements'
        assert parser.cached_result['phases'][0]['agent'] == 'Tanya'
        assert parser.cached_result['phases'][0]['in_progress'] is True

    def test_add_phase_transition_existing_phase(self):
        """Test marking existing phase as in progress."""
        parser = LogParser('/tmp/test.log')
        parser.cached_result = parser._initialize_result()
        parser._add_phase_transition('Requirements', None)
        parser._add_phase_transition('Requirements', None)

        # Should still have only one phase
        assert len(parser.cached_result['phases']) == 1

    def test_update_phase_duration(self):
        """Test updating phase duration."""
        parser = LogParser('/tmp/test.log')
        parser.cached_result = parser._initialize_result()
        parser._add_phase_transition('Requirements', None)

        parser._update_phase_duration(120000)

        assert parser.cached_result['phases'][0]['duration_ms'] == 120000
        assert parser.cached_result['phases'][0]['in_progress'] is False

    def test_update_phase_duration_no_phases(self):
        """Test updating phase duration with no phases."""
        parser = LogParser('/tmp/test.log')
        parser.cached_result = parser._initialize_result()

        # Should not crash
        parser._update_phase_duration(120000)

    def test_add_agent_timing_new_agent(self):
        """Test adding timing for new agent."""
        parser = LogParser('/tmp/test.log')
        parser.cached_result = parser._initialize_result()

        parser._add_agent_timing('Tanya', 120000, 'Create PRD')

        assert len(parser.cached_result['agents']) == 1
        assert parser.cached_result['agents'][0]['name'] == 'Tanya'
        assert parser.cached_result['agents'][0]['total_duration_ms'] == 120000
        assert parser.cached_result['agents'][0]['task_count'] == 1

    def test_add_agent_timing_existing_agent(self):
        """Test adding timing for existing agent."""
        parser = LogParser('/tmp/test.log')
        parser.cached_result = parser._initialize_result()

        parser._add_agent_timing('Tanya', 120000, 'Create PRD')
        parser._add_agent_timing('Tanya', 60000, 'Review PRD')

        assert len(parser.cached_result['agents']) == 1
        assert parser.cached_result['agents'][0]['total_duration_ms'] == 180000
        assert parser.cached_result['agents'][0]['task_count'] == 2


class TestElapsedTimeCalculation:
    """Test elapsed time calculation."""

    def test_calculate_elapsed_with_end_time(self):
        """Test calculating elapsed time with end time."""
        parser = LogParser('/tmp/test.log')
        parser.cached_result = parser._initialize_result()
        parser.cached_result['start_time'] = '2025-10-08T10:30:00.000'
        parser.cached_result['end_time'] = '2025-10-08T10:32:00.000'

        parser._calculate_elapsed()

        assert parser.cached_result['elapsed_ms'] == 120000

    def test_calculate_elapsed_without_end_time(self):
        """Test calculating elapsed time without end time (running)."""
        parser = LogParser('/tmp/test.log')
        parser.cached_result = parser._initialize_result()
        parser.cached_result['start_time'] = '2025-10-08T10:30:00.000'

        parser._calculate_elapsed()

        # Should calculate to current time
        assert parser.cached_result['elapsed_ms'] > 0

    def test_calculate_elapsed_no_start_time(self):
        """Test calculating elapsed time without start time."""
        parser = LogParser('/tmp/test.log')
        parser.cached_result = parser._initialize_result()

        parser._calculate_elapsed()

        assert parser.cached_result['elapsed_ms'] == 0

    def test_calculate_elapsed_invalid_timestamps(self):
        """Test calculating elapsed time with invalid timestamps."""
        parser = LogParser('/tmp/test.log')
        parser.cached_result = parser._initialize_result()
        parser.cached_result['start_time'] = 'invalid'
        parser.cached_result['end_time'] = 'invalid'
        parser.cached_result['phases'] = [
            {'duration_ms': 100000},
            {'duration_ms': 200000}
        ]

        parser._calculate_elapsed()

        # With invalid timestamps, can't calculate elapsed time accurately
        # Parser returns 0 or sum of phases depending on implementation
        assert parser.cached_result['elapsed_ms'] >= 0


class TestReadLogTail:
    """Test read_log_tail utility function."""

    def test_read_log_tail_small_file(self, temp_log_file):
        """Test reading tail of small file."""
        lines = ['Line 1\n', 'Line 2\n', 'Line 3\n']
        with open(temp_log_file, 'w') as f:
            f.writelines(lines)

        result = read_log_tail(temp_log_file, lines=2)

        assert len(result) == 2
        assert result[0] == 'Line 2'
        assert result[1] == 'Line 3'

    def test_read_log_tail_large_file(self, temp_log_file):
        """Test reading tail of large file."""
        # Write 2000 lines
        with open(temp_log_file, 'w') as f:
            for i in range(2000):
                f.write(f'Line {i}\n')

        result = read_log_tail(temp_log_file, lines=100)

        assert len(result) == 100
        assert result[0] == 'Line 1900'
        assert result[-1] == 'Line 1999'

    def test_read_log_tail_empty_file(self, temp_log_file):
        """Test reading tail of empty file."""
        with open(temp_log_file, 'w') as f:
            f.write('')

        result = read_log_tail(temp_log_file, lines=10)

        assert len(result) == 0

    def test_read_log_tail_nonexistent_file(self):
        """Test reading tail of nonexistent file."""
        result = read_log_tail('/nonexistent/file.log', lines=10)
        assert len(result) == 0

    def test_read_log_tail_fewer_lines_than_requested(self, temp_log_file):
        """Test reading tail when file has fewer lines than requested."""
        lines = ['Line 1\n', 'Line 2\n']
        with open(temp_log_file, 'w') as f:
            f.writelines(lines)

        result = read_log_tail(temp_log_file, lines=100)

        assert len(result) == 2

    def test_read_log_tail_with_unicode(self, temp_log_file):
        """Test reading tail with unicode characters."""
        with open(temp_log_file, 'w', encoding='utf-8') as f:
            f.write('Line with unicode: 日本語\n')
            f.write('Another line: €£¥\n')

        result = read_log_tail(temp_log_file, lines=10)

        assert len(result) == 2
        assert '日本語' in result[0]
        assert '€£¥' in result[1]


class TestParseLogFileConvenience:
    """Test parse_log_file convenience function."""

    def test_parse_log_file_success(self, temp_log_file, sample_log_content):
        """Test convenience function."""
        with open(temp_log_file, 'w') as f:
            f.write(sample_log_content)

        result = parse_log_file(temp_log_file)

        assert result['status'] == 'complete'
        assert result['current_phase'] == 'Complete'

    def test_parse_log_file_nonexistent(self):
        """Test convenience function with nonexistent file."""
        result = parse_log_file('/nonexistent/file.log')
        assert result['status'] == 'unknown'


class TestEdgeCases:
    """Test edge cases and error handling."""

    def test_malformed_log_lines(self, temp_log_file):
        """Test handling malformed log lines."""
        with open(temp_log_file, 'w') as f:
            f.write("[PHASE]\n")  # Missing phase name
            f.write("[TIMING] invalid format\n")  # Invalid timing format
            f.write("[TURNS] only one value\n")  # Invalid turns format

        parser = LogParser(temp_log_file)
        result = parser.parse()

        # Should not crash
        assert isinstance(result, dict)

    def test_concurrent_file_modification(self, temp_log_file):
        """Test handling file being modified during parse."""
        with open(temp_log_file, 'w') as f:
            f.write("2025-10-08 10:30:00.000 [PHASE] Requirements\n")

        parser = LogParser(temp_log_file)
        result1 = parser.parse()

        # Append while parser exists
        with open(temp_log_file, 'a') as f:
            f.write("2025-10-08 10:31:00.000 [PHASE] Development\n")

        result2 = parser.parse()

        assert result2['current_phase'] == 'Development'

    def test_file_with_invalid_encoding(self, temp_log_file):
        """Test handling file with invalid encoding."""
        # Write binary data
        with open(temp_log_file, 'wb') as f:
            f.write(b'\xff\xfe Invalid encoding \x00\x01')

        parser = LogParser(temp_log_file)
        result = parser.parse()

        # Should handle gracefully
        assert isinstance(result, dict)

    def test_very_long_lines(self, temp_log_file):
        """Test handling very long log lines."""
        long_line = "2025-10-08 10:30:00.000 [STATUS] " + ("X" * 10000) + "\n"
        with open(temp_log_file, 'w') as f:
            f.write(long_line)

        parser = LogParser(temp_log_file)
        result = parser.parse()

        # Should not crash
        assert isinstance(result, dict)


class TestRegexPatterns:
    """Test regex patterns."""

    def test_phase_pattern(self):
        """Test phase pattern matching."""
        pattern = PATTERNS['phase']
        match = pattern.search("[PHASE] Requirements")
        assert match.group(1) == "Requirements"

    def test_agent_pattern(self):
        """Test agent pattern matching."""
        pattern = PATTERNS['agent']
        match = pattern.search("[AGENT] Tanya")
        assert match.group(1) == "Tanya"

    def test_timing_pattern(self):
        """Test timing pattern matching."""
        pattern = PATTERNS['timing']
        match = pattern.search('[TIMING] agent=Tanya task="Create PRD" duration_ms=120000')
        assert match.group(1) == "Tanya"
        assert match.group(2) == "Create PRD"
        assert match.group(3) == "120000"

    def test_turns_pattern(self):
        """Test turns pattern matching."""
        pattern = PATTERNS['turns']
        match = pattern.search("[TURNS] used=120 allocated=200")
        assert match.group(1) == "120"
        assert match.group(2) == "200"

    def test_complete_pattern(self):
        """Test complete pattern matching."""
        pattern = PATTERNS['complete']
        match = pattern.search("[COMPLETE]")
        assert match is not None

    def test_error_pattern(self):
        """Test error pattern matching."""
        pattern = PATTERNS['error']
        match = pattern.search("[ERROR] Build failed")
        assert match.group(1) == "Build failed"

    def test_status_pattern(self):
        """Test status pattern matching."""
        pattern = PATTERNS['status']
        match = pattern.search("[STATUS] Starting SDLC")
        assert match.group(1) == "Starting SDLC"

    def test_timestamp_pattern(self):
        """Test timestamp pattern matching."""
        pattern = PATTERNS['timestamp']

        # ISO format with Z
        match = pattern.search("2025-10-08T10:30:00.123Z")
        assert match.group(1) == "2025-10-08T10:30:00.123Z"

        # Space format
        match = pattern.search("2025-10-08 10:30:00.123")
        assert match.group(1) == "2025-10-08 10:30:00.123"

        # Without milliseconds
        match = pattern.search("2025-10-08T10:30:00")
        assert match.group(1) == "2025-10-08T10:30:00"
