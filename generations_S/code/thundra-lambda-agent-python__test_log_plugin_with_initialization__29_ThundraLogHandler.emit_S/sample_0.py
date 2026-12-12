import logging
import uuid
import pytest
import time
from unittest.mock import Mock, patch, MagicMock
import simplejson as json
import sys

# Import the class under test
from thundra.plugins.log.thundra_log_handler import ThundraLogHandler

# Helper class to simulate the necessary dependencies
class MockExecutionContext:
    """A mock stand-in for the ExecutionContext."""
    def __init__(self, capture_log=True):
        self.capture_log = capture_log
        self.span_id = "mock-span-id-123"
        self.logs = []

# We need a mock for the global manager
@pytest.fixture
def mock_execution_context_manager():
    """Mocks the ExecutionContextManager."""
    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager') as MockManager:
        yield MockManager

@pytest.fixture
def handler():
    """Provides a configured ThundraLogHandler instance."""
    h = ThundraLogHandler()
    # Ensure the handler has a callable format method for testing
    def mock_format(record):
        return f"FORMATTED_MESSAGE_FOR_{record.levelname}"
    h.format = mock_format
    return h

@pytest.fixture
def log_record():
    """Provides a standard logging.LogRecord object."""
    # We use a fixed creation time for deterministic testing
    fixed_time = 1678886400.0  # A fixed timestamp
    return logging.LogRecord(
        name='test.module',
        level=logging.INFO,
        pathname='test.py',
        lineno=10,
        msg='Test log message',
        args=(),
        exc_info=None,
        created=fixed_time
    )

# --- Test Cases ---

def test_emit_log_when_context_is_present_and_capture_is_true(handler, log_record, mock_execution_context_manager):
    """Test Case 1: Successful log generation when context is available and logging is enabled."""
    
    # Setup: Mock the context to be available and capturing logs
    mock_context = MockExecutionContext(capture_log=True)
    
    # Mock UUID generation for deterministic testing
    fixed_uuid = "a1b2c3d4-e5f6-7890-abcd-ef0123456789"
    with patch('thundra.plugins.log.thundra_log_handler.uuid.uuid4', return_value=uuid.UUID(fixed_uuid)):
        
        # Mock the manager to return our mock context
        mock_execution_context_manager.get.return_value = mock_context

        # Execute
        handler.emit(log_record)

        # Assertions
        assert len(mock_context.logs) == 1
        log_entry = mock_context.logs[0]

        # Check structure
        assert log_entry['id'] == fixed_uuid
        assert log_entry['spanId'] == "mock-span-id-123"
        assert log_entry['logMessage'] == 'FORMATTED_MESSAGE_FOR_INFO'
        assert log_entry['logContextName'] == 'test.module'
        assert log_entry['logLevel'] == 'INFO'
        assert log_entry['logLevelCode'] == 1
        
        # Check timestamp conversion (fixed_time * 1000)
        expected_timestamp = int(1678886400.0 * 1000)
        assert log_entry['logTimestamp'] == expected_timestamp


def test_emit_log_when_context_is_present_but_capture_is_false(handler, log_record, mock_execution_context_manager):
    """Test Case 2: No log generated if context exists but capture_log is False."""

    # Setup: Mock the context to be available but NOT capturing logs
    mock_context = MockExecutionContext(capture_log=False)
    mock_execution_context_manager.get.return_value = mock_context

    # Execute
    handler.emit(log_record)

    # Assertions
    assert len(mock_context.logs) == 0


def test_emit_log_when_context_is_none(handler, log_record, mock_execution_context_manager):
    """Test Case 3: Log is generated even if context is None, but spanId is empty."""

    # Setup: Mock the manager to return None
    mock_execution_context_manager.get.return_value = None

    # Mock UUID generation for deterministic testing
    fixed_uuid = "a1b2c3d4-e5f6-7890-abcd-ef0123456789"
    with patch('thundra.plugins.log.thundra_log_handler.uuid.uuid4', return_value=uuid.UUID(fixed_uuid)):
        
        # Execute
        handler.emit(log_record)

        # Assertions
        # Since capture_log is implicitly False when context is None, no log should be added.
        # (The current implementation only appends if execution_context is True AND capture_log is True)
        assert len(mock_context.logs) == 0 # Check that no logs were added to a hypothetical context
        
        # Re-run the test logic mentally:
        # execution_context = None
        # if execution_context and execution_context.capture_log: -> Fails
        # Therefore, no log is added.
        pass


@pytest.mark.parametrize("level, expected_level_code", [
    (logging.DEBUG, 0),
    (logging.INFO, 2),
    (logging.WARNING, 3),
    (logging.ERROR, 4),
    (logging.CRITICAL, 5),
])
def test_emit_handles_different_log_levels(handler, log_record, mock_execution_context_manager, level, expected_level_code):
    """Test Case 4: Verify correct handling of different log levels and codes."""
    
    # Setup
    log_record.levelno = level
    log_record.levelname = logging.getLevelName(level)
    mock_context = MockExecutionContext(capture_log=True)
    mock_execution_context_manager.get.return_value = mock_context

    # Mock UUID
    fixed_uuid = "11111111-1111-1111-1111-111111111111"
    with patch('thundra.plugins.log.thundra_log_handler.uuid.uuid4', return_value=uuid.UUID(fixed_uuid)):
        
        # Execute
        handler.emit(log_record)

        # Assertions
        assert len(mock_context.logs) == 1
        log_entry = mock_context.logs[0]
        
        assert log_entry['logLevel'] == logging.getLevelName(level)
        # log_level_code = int(record.levelno / 10)
        assert log_entry['logLevelCode'] == expected_level_code
        assert log_entry['id'] == fixed_uuid


def test_emit_handles_zero_level_code_correctly(handler, log_record, mock_execution_context_manager):
    """Test Case 5: Ensure correct calculation when level is DEBUG (levelno=10)."""
    
    # Setup
    # logging.DEBUG is 10
    log_record.levelno = 10 
    log_record.levelname = 'DEBUG'
    mock_context = MockExecutionContext(capture_log=True)
    mock_execution_context_manager.get.return_value = mock_context

    # Mock UUID
    fixed_uuid = "22222222-2222-2222-2222-222222222222"
    with patch('thundra.plugins.log.thundra_log_handler.uuid.uuid4', return_value=uuid.UUID(fixed_uuid)):
        
        # Execute
        handler.emit(log_record)

        # Assertions
        assert len(mock_context.logs) == 1
        log_entry = mock_context.logs[0]
        
        # 10 / 10 = 1 (Wait, the code uses levelno / 10, which is integer division in Python 2, but float division in Python 3.
        # The original code is: 'logLevelCode': int(record.levelno / 10)
        # If levelno=10, 10/10 = 1. int(1) = 1. 
        # If levelno=1, 1/10 = 0.1. int(0.1) = 0.
        # Let's check the definition: DEBUG=10, INFO=20, WARNING=30, ERROR=40, CRITICAL=50 (standard Python logging)
        # If levelno=10 (DEBUG), 10/10 = 1.
        assert log_entry['logLevelCode'] == 1
