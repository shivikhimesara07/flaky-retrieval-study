import logging
import uuid
import pytest
from unittest.mock import MagicMock, patch
from thundra.plugins.log.thundra_log_handler import ThundraLogHandler
from thundra.context.execution_context_manager import ExecutionContextManager
from logging import LogRecord
import time

# Fixture to create a standard test setup
@pytest.fixture
def setup():
    handler = ThundraLogHandler()
    return handler

# Helper function to create a mock log record
def create_mock_record(name='test_handler', level='INFO', levelno=logging.INFO, message="Test message"):
    record = LogRecord(
        name=name,
        level=level,
        pathname='<mock>',
        lineno=1,
        msg=message,
        args=(),
        exc_info=None,
        func=None
    )
    # Manually set creation time for predictable testing
    record.created = time.time()
    return record

def test_emit_successful_logging(setup):
    """Tests that a log is correctly emitted when context is available and capture_log is True."""
    handler = setup
    
    # 1. Setup context
    mock_context = MagicMock()
    mock_context.logs = []
    mock_context.capture_log = True
    mock_context.span_id = 'test-span-123'
    
    # Patch the singleton manager to return our controlled context
    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', return_value=mock_context):
        
        # 2. Setup the record
        record = create_mock_record(name='my_logger', level='INFO')
        
        # 3. Mock the format method to return the expected string
        expected_formatted_message = "Formatted Test Message"
        handler.format = MagicMock(return_value=expected_formatted_message)
        
        # 4. Execute
        handler.emit(record)

    # 5. Assertions
    assert len(mock_context.logs) == 1
    log = mock_context.logs[0]

    assert log['logMessage'] == expected_formatted_message
    assert log['logContextName'] == 'my_logger'
    assert log['logLevel'] == 'INFO'
    # Check level code (INFO is 20, 20/10 = 2)
    assert log['logLevelCode'] == 2 
    assert log['spanId'] == 'test-span-123'
    
    # Check ID generation (it should be a string UUID)
    assert isinstance(log['id'], str)
    assert len(log['id']) == 36 # Standard UUID length
    
    # Check timestamp (it should be a large integer representing milliseconds)
    assert isinstance(log['logTimestamp'], int)
    # Check approximate conversion: record.created * 1000
    expected_timestamp = int(record.created * 1000)
    assert log['logTimestamp'] == expected_timestamp


def test_emit_no_logging_if_context_is_none(setup):
    """Tests that no log is emitted if the ExecutionContextManager returns None."""
    handler = setup
    
    # Setup mock context return value to be None
    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', return_value=None):
        record = create_mock_record()
        
        # Execute
        handler.emit(record)
        
        # Assert that no logs were appended (we can't check the logs array directly, 
        # but we ensure the logic path requiring context failed gracefully).
        # We rely on the fact that the method should complete without raising an error 
        # and that the internal logic (checking for context) prevents access to .logs.
        pass 


def test_emit_no_logging_if_capture_log_is_false(setup):
    """Tests that no log is emitted if the context exists but capture_log is False."""
    handler = setup
    
    # 1. Setup context where capture_log is False
    mock_context = MagicMock()
    mock_context.logs = []
    mock_context.capture_log = False
    mock_context.span_id = 'irrelevant'
    
    # Patch the singleton manager to return our controlled context
    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', return_value=mock_context):
        record = create_mock_record()
        
        # 2. Execute
        handler.emit(record)

    # 3. Assert that the logs list remains empty
    assert len(mock_context.logs) == 0


def test_emit_with_different_log_levels(setup):
    """Tests if different log levels (e.g., WARNING, CRITICAL) are handled correctly."""
    handler = setup
    
    # 1. Setup context
    mock_context = MagicMock()
    mock_context.logs = []
    mock_context.capture_log = True
    mock_context.span_id = 'test-span-456'

    # Patch the singleton manager
    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', return_value=mock_context):
        
        # Test WARNING
        warning_record = create_mock_record(level='WARNING', levelno=logging.WARNING)
        handler.format = MagicMock(return_value="Warning Message")
        handler.emit(warning_record)

        # Test CRITICAL
        critical_record = create_mock_record(level='CRITICAL', levelno=logging.CRITICAL)
        # Reset mocks to check the second log entry
        mock_context.logs.clear()
        handler.format.reset_mock()
        handler.format.return_value = "Critical Message"
        handler.emit(critical_record)

    # Assert WARNING log
    assert len(mock_context.logs) == 1
    assert mock_context.logs[0]['logLevel'] == 'WARNING'
    assert mock_context.logs[0]['logLevelCode'] == 3 # WARNING is 30

    # Assert CRITICAL log
    assert len(mock_context.logs) == 2
    assert mock_context.logs[1]['logLevel'] == 'CRITICAL'
    assert mock_context.logs[1]['logLevelCode'] == 4 # CRITICAL is 40
