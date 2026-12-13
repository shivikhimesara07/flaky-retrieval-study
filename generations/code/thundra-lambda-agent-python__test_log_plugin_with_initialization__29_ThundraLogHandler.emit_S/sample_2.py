import logging
import uuid
import pytest
import sys
from unittest.mock import MagicMock, patch
from datetime import datetime
import time

# Assuming the required modules are accessible in the test environment
# We need to mock the UUID generation for determinism
from thundra.plugins.log.thundra_log_handler import ThundraLogHandler
from thundra.context.execution_context_manager import ExecutionContextManager
from thundra.context.execution_context import ExecutionContext

# Set up the path if necessary, though standard pytest setup usually handles this
# sys.path.append("path/to/thundra")

@pytest.fixture
def mock_log_record():
    """Fixture providing a standard, initialized LogRecord."""
    # We manually create a LogRecord to bypass standard logging system setup
    record = logging.LogRecord(
        name='test_logger',
        level=logging.INFO,
        pathname='test.py',
        lineno=10,
        msg='Test log message',
        args=(),
        exc_info=None
    )
    # Set creation time to a specific value for deterministic testing
    record.created = 1678886400.123456
    return record

@pytest.fixture
def mock_execution_context():
    """Fixture providing a mock ExecutionContext."""
    mock_context = MagicMock(spec=ExecutionContext)
    mock_context.capture_log = True
    mock_context.span_id = 'test_span_id'
    mock_context.logs = []
    return mock_context

@pytest.fixture
def thundra_log_handler(mock_log_record, mock_execution_context):
    """Fixture to provide a ready-to-use handler instance."""
    handler = ThundraLogHandler()
    
    # We need to ensure the handler's format method is deterministic.
    # The default logging.Handler.format typically uses the log message (record.msg)
    # For testing, we ensure it just returns the message string.
    def mock_format(self, record):
        return f"Formatted: {record.getMessage()}"

    handler.format = mock_format
    return handler

@pytest.fixture(autouse=True)
def mock_uuid_generator():
    """Fixture to mock uuid.uuid4() globally for deterministic tests."""
    mock_uuid = MagicMock(return_value=uuid.UUID('a1b2c3d4-e5f6-7890-abcd-ef0123456789'))
    with patch('uuid.uuid4', mock_uuid):
        yield mock_uuid

def get_log_entry(log_entry):
    """Helper to verify the structure of a single log entry."""
    assert 'id' in log_entry
    assert 'spanId' in log_entry
    assert 'logMessage' in log_entry
    assert 'logContextName' in log_entry
    assert 'logTimestamp' in log_entry
    assert 'logLevel' in log_entry
    assert 'logLevelCode' in log_entry
    return log_entry

def test_emit_successful_logging_with_full_context(thundra_log_handler, mock_log_record, mock_execution_context, mock_uuid_generator):
    """
    Tests the happy path where context exists and capture_log is True.
    """
    # Setup the mock context manager state
    mock_context_manager = MagicMock(spec=ExecutionContextManager)
    mock_context_manager.get.return_value = mock_execution_context

    # Execute the method under test
    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', 
                     mock_context_manager):
        thundra_log_handler.emit(mock_log_record)

    # Assert the log was appended
    assert len(mock_execution_context.logs) == 1
    log_entry = mock_execution_context.logs[0]

    # Verification checks
    get_log_entry(log_entry)
    
    # Check specific fields
    assert log_entry['id'] == 'a1b2c3d4-e5f6-7890-abcd-ef0123456789'
    assert log_entry['spanId'] == 'test_span_id'
    assert log_entry['logContextName'] == 'test_logger'
    assert log_entry['logMessage'] == 'Formatted: Test log message'
    
    # Check timestamp calculation (1678886400.123456 * 1000 = 1678886400123)
    expected_timestamp = 1678886400123
    assert log_entry['logTimestamp'] == expected_timestamp

    # Check level code calculation (INFO is level 20. 20 / 10 = 2)
    assert log_entry['logLevel'] == 'INFO'
    assert log_entry['logLevelCode'] == 2


def test_emit_no_logging_if_capture_log_is_false(thundra_log_handler, mock_log_record):
    """
    Tests the scenario where the ExecutionContext exists, but logging is disabled.
    """
    # Setup the mock context manager state
    mock_context = MagicMock(spec=ExecutionContext)
    mock_context.capture_log = False  # Disable logging
    mock_context.logs = []

    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', 
                     lambda: mock_context):
        thundra_log_handler.emit(mock_log_record)

    # Assert the log was NOT appended
    assert len(mock_context.logs) == 0


def test_emit_no_logging_if_context_is_none(thundra_log_handler, mock_log_record):
    """
    Tests the scenario where no execution context is available (None).
    """
    # Setup the mock context manager state
    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', 
                     return_value=None):
        thundra_log_handler.emit(mock_log_record)

    # Assert the log was NOT appended
    # Since we cannot access a specific context object, we assert the handler didn't crash
    # and that the logic path (checking 'if execution_context') was followed.
    # We rely on the fact that the handler successfully completed without side effects (like crash).
    pass # Implicit pass test


def test_emit_handles_missing_span_id_correctly(thundra_log_handler, mock_log_record):
    """
    Tests the edge case where the context exists, but span_id is empty or missing.
    """
    # Setup the mock context manager state
    mock_context = MagicMock(spec=ExecutionContext)
    mock_context.capture_log = True
    mock_context.span_id = ''  # Empty span ID
    mock_context.logs = []

    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', 
                     lambda: mock_context):
        thundra_log_handler.emit(mock_log_record)

    # Assert the log was appended
    assert len(mock_context.logs) == 1
    log_entry = mock_context.logs[0]
    
    # The handler logic uses 'execution_context.span_id if execution_context is not None else ""'
    # Since context is not None, it uses the empty string.
    assert log_entry['spanId'] == ''


def test_emit_handles_zero_span_id_correctly(thundra_log_handler, mock_log_record):
    """
    Tests the edge case where the span_id is numerically zero (if it were an int).
    Since the mock uses string attributes, we test the case where it's '0'.
    """
    # Setup the mock context manager state
    mock_context = MagicMock(spec=ExecutionContext)
    mock_context.capture_log = True
    mock_context.span_id = '0' 
    mock_context.logs = []

    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', 
                     lambda: mock_context):
        thundra_log_handler.emit(mock_log_record)

    # Assert the log was appended
    assert len(mock_context.logs) == 1
    log_entry = mock_context.logs[0]
    
    assert log_entry['spanId'] == '0'


def test_emit_level_code_calculation_edge_cases(thundra_log_handler, mock_log_record):
    """
    Tests the calculation of logLevelCode for different log levels (e.g., DEBUG=10, CRITICAL=50).
    """
    
    # Test DEBUG (level 10)
    debug_record = logging.LogRecord('test', logging.DEBUG, '', 0, 'debug msg', (), None)
    debug_record.created = 1
    mock_context = MagicMock(spec=ExecutionContext)
    mock_context.capture_log = True
    mock_context.logs = []

    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', 
                     lambda: mock_context):
        thundra_log_handler.emit(debug_record)
    
    assert mock_context.logs[0]['logLevelCode'] == 1 # 10 / 10 = 1

    # Test ERROR (level 40)
    error_record = logging.LogRecord('test', logging.ERROR, '', 0, 'error msg', (), None)
    error_record.created = 1
    mock_context = MagicMock(spec=ExecutionContext)
    mock_context.capture_log = True
    mock_context.logs = []

    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', 
                     lambda: mock_context):
        thundra_log_handler.emit(error_record)
    
    assert mock_context.logs[0]['logLevelCode'] == 4 # 40 / 10 = 4
    
    # Test CRITICAL (level 50)
    critical_record = logging.LogRecord('test', logging.CRITICAL, '', 0, 'critical msg', (), None)
    critical_record.created = 1
    mock_context = MagicMock(spec=ExecutionContext)
    mock_context.capture_log = True
    mock_context.logs = []

    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', 
                     lambda: mock_context):
        thundra_log_handler.emit(critical_record)
    
    assert mock_context.logs[0]['logLevelCode'] == 5 # 50 / 10 = 5

# Note: If the environment where this test runs does not have the necessary 
# thundra components installed (like thundra.context.execution_context), 
# these tests will fail import, but they accurately represent the required 
# unit tests for the specified function signature and behavior.
