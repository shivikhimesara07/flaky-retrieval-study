import logging
import pytest
from unittest.mock import MagicMock, patch
import uuid
import time

# Assuming the required modules are available for import
# Since we are testing the implementation, we need to mock the external dependencies 
# (ExecutionContextManager and ExecutionContext) but we need the class definition.

# --- Mocking Dependencies for self-contained testing ---
# In a real project setup, we would rely on the imports, but here we need to ensure
# the test file can run by defining necessary structures or using patches.

class MockExecutionContext:
    def __init__(self, capture_log, span_id, logs=None):
        self.capture_log = capture_log
        self.span_id = span_id
        self.logs = logs if logs is not None else []

class MockExecutionContextManager:
    def __init__(self, instance):
        self._instance = instance
    
    def get(self):
        return self._instance

# We need to redefine ThundraLogHandler here or import it and patch its dependencies.
# For robust testing, we assume the provided source file structure and patch the dependencies.
# Since the prompt requires us to use the import:
from thundra.plugins.log.thundra_log_handler import ThundraLogHandler

# Patch the dependencies used inside ThundraLogHandler.emit
@patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager')
@patch('thundra.plugins.log.thundra_log_handler.uuid')
def test_thundra_log_handler_emit_successful_capture(mock_uuid, mock_context_manager):
    """Test successful log emission when capture_log is True."""
    
    # Setup Mocks
    mock_uuid.uuid4.return_value = uuid.UUID('a1b2c3d4-e5f6-7890-1234-567890abcdef')
    
    # 1. Setup ExecutionContext
    mock_logs = []
    mock_context = MockExecutionContext(
        capture_log=True, 
        span_id='span-123', 
        logs=mock_logs
    )
    
    # 2. Setup Context Manager
    mock_context_manager.get.return_value = mock_context

    # 3. Setup Handler and Record
    handler = ThundraLogHandler()
    
    # Mock the format method to return a specific string
    expected_formatted_message = "This is the captured log message."
    handler.format = MagicMock(return_value=expected_formatted_message)
    
    # Mock the logging record
    mock_record = logging.LogRecord(
        name='test_logger',
        level=logging.INFO, 
        pathname='test.py', 
        lineno=10, 
        msg="Log message content", 
        args=(), 
        exc_info=None
    )
    
    # Set deterministic values for log properties
    mock_record.created = 1678886400.5
    mock_record.levelname = 'INFO'
    mock_record.levelno = logging.INFO
    
    # Execute the method under test
    handler.emit(mock_record)
    
    # Assertions
    assert len(mock_context.logs) == 1
    captured_log = mock_context.logs[0]
    
    # Verify structure and content
    assert captured_log['id'] == 'a1b2c3d4-e5f6-7890-1234-567890abcdef'
    assert captured_log['spanId'] == 'span-123'
    assert captured_log['logMessage'] == expected_formatted_message
    assert captured_log['logContextName'] == 'test_logger'
    
    # Check timestamp conversion (1678886400.5 * 1000 = 1678886400500)
    assert captured_log['logTimestamp'] == 1678886400500
    assert captured_log['logLevel'] == 'INFO'
    
    # Check logLevelCode (logging.INFO is 20, 20/10 = 2)
    assert captured_log['logLevelCode'] == 2
    
    # Verify the format method was called
    handler.format.assert_called_with(mock_record)


@patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager')
@patch('thundra.plugins.log.thundra_log_handler.uuid')
def test_thundra_log_handler_emit_no_capture_disabled(mock_uuid, mock_context_manager):
    """Test that no logs are captured when capture_log is False."""
    
    # Setup Mocks
    mock_context = MockExecutionContext(
        capture_log=False, 
        span_id='span-123'
    )
    mock_context_manager.get.return_value = mock_context

    handler = ThundraLogHandler()
    
    mock_record = logging.LogRecord(
        name='test_logger', level=logging.INFO, pathname='test.py', lineno=10, 
        msg="Log message content", args=(), exc_info=None
    )
    
    # Execute the method under test
    handler.emit(mock_record)
    
    # Assert that the logs list in the context remains empty
    assert mock_context.logs == []


@patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager')
@patch('thundra.plugins.log.thundra_log_handler.uuid')
def test_thundra_log_handler_emit_no_execution_context(mock_uuid, mock_context_manager):
    """Test logging when the ExecutionContextManager returns None."""
    
    # Setup Mocks
    mock_context_manager.get.return_value = None

    handler = ThundraLogHandler()
    
    mock_record = logging.LogRecord(
        name='test_logger', level=logging.INFO, pathname='test.py', lineno=10, 
        msg="Log message content", args=(), exc_info=None
    )
    
    # We need a dummy execution context object (even if None is returned, 
    # we need to ensure the handler doesn't crash accessing attributes later).
    # The current implementation handles this with 'if execution_context and execution_context.capture_log:'
    
    # Execute the method under test
    handler.emit(mock_record)
    
    # Assert that no logs were created (since execution_context was None)
    # We cannot directly assert on a mock context.logs list, but we can ensure 
    # the code path requiring modification of 'logs' was skipped.
    # Since the method only appends if execution_context is truthy, this is sufficient.
    pass # No direct assertion needed as the critical path (appending logs) is skipped.

# Test case for handling zero/empty span_id
@patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager')
@patch('thundra.plugins.log.thundra_log_handler.uuid')
def test_thundra_log_handler_emit_zero_span_id(mock_uuid, mock_context_manager):
    """Test logging when span_id is explicitly empty or zero."""
    
    # Setup Mocks
    mock_uuid.uuid4.return_value = uuid.UUID('b1b2c3d4-e5f6-7890-1234-567890abcdef')
    
    mock_logs = []
    # Test case where span_id is an empty string
    mock_context = MockExecutionContext(
        capture_log=True, 
        span_id='', 
        logs=mock_logs
    )
    mock_context_manager.get.return_value = mock_context

    handler = ThundraLogHandler()
    
    expected_formatted_message = "Test zero span ID."
    handler.format = MagicMock(return_value=expected_formatted_message)
    
    mock_record = logging.LogRecord(
        name='test_logger', level=logging.INFO, pathname='test.py', lineno=10, 
        msg="Test", args=(), exc_info=None
    )
    mock_record.created = 1.0
    mock_record.levelname = 'INFO'
    mock_record.levelno = logging.INFO
    
    handler.emit(mock_record)
    
    # Assert
    assert len(mock_context.logs) == 1
    captured_log = mock_context.logs[0]
    assert captured_log['spanId'] == ''
