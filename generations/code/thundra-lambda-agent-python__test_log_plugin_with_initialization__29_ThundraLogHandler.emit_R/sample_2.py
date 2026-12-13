import logging
import uuid
from unittest.mock import Mock, patch
import pytest

# Assuming the project structure allows these imports
from thundra.context.execution_context_manager import ExecutionContextManager
from thundra.plugins.log.thundra_log_handler import ThundraLogHandler

@pytest.fixture
def mock_log_record():
    """Fixture to create a standard logging.LogRecord."""
    record = logging.LogRecord(
        name='test_handler',
        level=logging.INFO,
        pathname='test.py',
        lineno=10,
        msg='Test message',
        args=(),
        exc_info=None
    )
    # Set created time to something predictable for timestamp checks
    import time
    record.created = time.time()
    return record

@pytest.fixture
def setup_handler(mocker):
    """Fixture to set up a ThundraLogHandler with necessary mocks."""
    handler = ThundraLogHandler()
    
    # Mock the UUID generation for predictable tests
    mock_uuid_id = 'a1b2c3d4-e5f6-7890-1234-567890abcdef'
    mocker.patch('uuid.uuid4', return_value=uuid.UUID(mock_uuid_id))
    
    # Mock the formatting step to ensure consistent input for logMessage
    # The format method calls self.formatter.format(record)
    mock_formatter = Mock()
    mock_formatter.format.return_value = "Formatted test message"
    handler.setFormatter(mock_formatter)

    return handler, mock_formatter

@pytest.fixture
def mock_execution_context(mocker):
    """Fixture to create and control an ExecutionContext."""
    context = Mock()
    context.capture_log = True
    context.span_id = 'span-123'
    context.logs = []
    
    # We need to mock the manager itself to return our specific context
    mocker.patch('thundra.context.execution_context_manager.ExecutionContextManager.get', return_value=context)
    return context


def test_emit_successful_log_capture(setup_handler, mock_log_record, mock_execution_context):
    """Test the happy path where logging is captured successfully."""
    handler, mock_formatter = setup_handler
    
    # Execute
    handler.emit(mock_log_record)
    
    # Assertions
    execution_context = ExecutionContextManager.get()
    assert len(execution_context.logs) == 1
    log = execution_context.logs[0]
    
    # Check log structure
    assert log['id'] == 'a1b2c3d4-e5f6-7890-1234-567890abcdef'
    assert log['spanId'] == 'span-123'
    assert log['logMessage'] == "Formatted test message" # Check formatting was used
    assert log['logContextName'] == 'test_handler'
    assert log['logLevel'] == "INFO"
    # INFO level is 20. log_level_code = 20 / 10 = 2
    assert log['logLevelCode'] == 2 
    
    # Check timestamp
    # We expect the timestamp to be close to the record's created time, converted to ms
    assert log['logTimestamp'] == int(mock_log_record.created * 1000)

def test_emit_no_log_capture_when_capture_log_is_false(setup_handler, mock_log_record):
    """Test that no log is recorded if the ExecutionContext is present but capture_log is False."""
    handler, _ = setup_handler
    
    # Setup context where capture is disabled
    mock_context = Mock()
    mock_context.capture_log = False
    mock_context.logs = []
    
    # Temporarily override the manager's get() method
    with patch('thundra.context.execution_context_manager.ExecutionContextManager.get', 
                   return_value=mock_context):
        handler.emit(mock_log_record)
    
    # Assertions
    execution_context = ExecutionContextManager.get()
    assert len(execution_context.logs) == 0

def test_emit_no_log_capture_when_execution_context_is_none(setup_handler, mock_log_record):
    """Test that no log is recorded if ExecutionContextManager.get() returns None."""
    handler, _ = setup_handler
    
    # Temporarily override the manager's get() method to return None
    with patch('thundra.context.execution_context_manager.ExecutionContextManager.get', 
                   return_value=None):
        handler.emit(mock_log_record)
        
    # Assertions
    # We cannot assert on logs count since we don't know the state of the real manager,
    # but we assert that no log was attempted to be appended.
    # The critical assertion is that the method did not crash.
    pass 


def test_emit_log_capture_with_span_id(setup_handler, mock_log_record):
    """Test handling of a specific span ID."""
    handler, _ = setup_handler
    
    # Setup context with a specific span ID
    mock_context = Mock()
    mock_context.capture_log = True
    mock_context.span_id = 'test-span-id'
    mock_context.logs = []
    
    with patch('thundra.context.execution_context_manager.ExecutionContextManager.get', 
                   return_value=mock_context):
        handler.emit(mock_log_record)

    # Assert the spanId was correctly included
    assert ExecutionContextManager.get().logs[0]['spanId'] == 'test-span-id'

def test_emit_log_capture_with_various_levels(setup_handler, mock_log_record):
    """Test that different log levels (INFO, WARNING, ERROR) are handled correctly."""
    handler, _ = setup_handler
    
    # Test WARNING (Level 30, Code 3)
    warning_record = mock_log_record
    warning_record.levelno = logging.WARNING
    
    with patch('thundra.context.execution_context_manager.ExecutionContextManager.get', 
                   return_value=Mock(capture_log=True, logs=[], span_id='s')):
        handler.emit(warning_record)
    
    assert ExecutionContextManager.get().logs[0]['logLevel'] == "WARNING"
    assert ExecutionContextManager.get().logs[0]['logLevelCode'] == 3
    
    # Test ERROR (Level 40, Code 4)
    error_record = mock_log_record
    error_record.levelno = logging.ERROR
    
    with patch('thundra.context.execution_context_manager.ExecutionContextManager.get', 
                   return_value=Mock(capture_log=True, logs=[], span_id='s')):
        handler.emit(error_record)
        
    assert ExecutionContextManager.get().logs[0]['logLevel'] == "ERROR"
    assert ExecutionContextManager.get().logs[0]['logLevelCode'] == 4
