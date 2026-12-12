import logging
import uuid
from unittest.mock import MagicMock, patch
import pytest
from thundra.plugins.log.thundra_log_handler import ThundraLogHandler
from thundra.context.execution_context_manager import ExecutionContextManager
from logging import LogRecord

# Fixture to provide a standard handler instance
@pytest.fixture
def log_handler():
    handler = ThundraLogHandler()
    # Mock the format method to return a predictable string
    handler.format = MagicMock(return_value="TEST_FORMATTED_MESSAGE")
    return handler

# --- Helper function to create a mock LogRecord ---
def create_mock_record(message="Test Message", level=logging.INFO, name="test_logger", created_time=None):
    if created_time is None:
        created_time = 1678886400.0  # A fixed timestamp for predictability
    
    record = LogRecord(
        name=name, 
        level=level, 
        pathname="test.py", 
        lineno=1, 
        msg=message, 
        args=(), 
        exc_info=None, 
        func="test_function", 
        sinfo=None
    )
    # Ensure levelname is set correctly
    record.levelname = logging.getLevelName(level)
    record.created = created_time
    return record

@patch('uuid.uuid4')
def test_emit_successful_logging_with_context(mock_uuid_uuid4, log_handler):
    """Tests successful emission when ExecutionContext is available and capture_log is True."""
    
    # 1. Setup Mock Context
    mock_context = MagicMock()
    mock_context.capture_log = True
    mock_context.span_id = "mock_span_id_123"
    mock_context.logs = []
    
    # Mock the singleton manager to return our context
    ExecutionContextManager.get = MagicMock(return_value=mock_context)
    
    # 2. Setup Record
    record = create_mock_record(
        message="Info Log Test", 
        level=logging.INFO, 
        name="test_module", 
        created_time=1678886400.0
    )
    
    # Mock UUID to return a specific value for deterministic testing
    mock_uuid_uuid4.return_value = uuid.UUID('a1b2c3d4-e5f6-7890-1234-567890abcdef')

    # 3. Execute
    log_handler.emit(record)
    
    # 4. Assertions
    
    # Check that formatting was called
    log_handler.format.assert_called_once_with(record)
    
    # Check that the log was appended to the context
    assert len(mock_context.logs) == 1
    log = mock_context.logs[0]
    
    # Verify log content
    assert log['id'] == 'a1b2c3d4-e5f6-7890-1234-567890abcdef'
    assert log['spanId'] == 'mock_span_id_123'
    assert log['logMessage'] == "TEST_FORMATTED_MESSAGE"
    assert log['logContextName'] == 'test_module'
    # 1678886400.0 * 1000 = 1678886400000
    assert log['logTimestamp'] == 1678886400000
    assert log['logLevel'] == "INFO"
    # INFO level is 20. 20 / 10 = 2
    assert log['logLevelCode'] == 2

@patch('uuid.uuid4')
def test_emit_suppressed_logging_when_capture_is_false(mock_uuid_uuid4, log_handler):
    """Tests that emission is skipped if capture_log is False."""
    
    # 1. Setup Mock Context
    mock_context = MagicMock()
    mock_context.capture_log = False
    mock_context.logs = []
    
    ExecutionContextManager.get = MagicMock(return_value=mock_context)
    
    # 2. Setup Record
    record = create_mock_record()
    
    # 3. Execute
    log_handler.emit(record)
    
    # 4. Assertions
    
    # Check that formatting was still called (since it happens before the check)
    log_handler.format.assert_called_once_with(record)
    
    # Check that the log was NOT appended
    assert len(mock_context.logs) == 0

def test_emit_no_context_available(log_handler):
    """Tests that emission proceeds safely when ExecutionContextManager returns None."""
    
    # 1. Setup Mock Context: None
    ExecutionContextManager.get = MagicMock(return_value=None)
    
    # 2. Setup Record
    record = create_mock_record()
    
    # 3. Execute
    log_handler.emit(record)
    
    # 4. Assertions
    
    # Check that formatting was called
    log_handler.format.assert_called_once_with(record)
    
    # Although we don't have a mock context to check logs on, 
    # the code should execute without raising an AttributeError or TypeError.
    # If it reaches here, the test passes the safety check.

@patch('uuid.uuid4')
def test_emit_logging_with_different_levels_and_contexts(mock_uuid_uuid4, log_handler):
    """Tests correct handling of different logging levels and context names."""
    
    # 1. Setup Mock Context
    mock_context = MagicMock()
    mock_context.capture_log = True
    mock_context.span_id = "level_span_id"
    mock_context.logs = []
    ExecutionContextManager.get = MagicMock(return_value=mock_context)
    
    # 2. Setup Record (Warning level: 30)
    record = create_mock_record(
        message="Warning test", 
        level=logging.WARNING, 
        name="critical_service", 
        created_time=1678886400.0
    )
    
    mock_uuid_uuid4.return_value = uuid.UUID('00000000-0000-0000-0000-000000000000')
    
    # 3. Execute
    log_handler.emit(record)
    
    # 4. Assertions
    assert len(mock_context.logs) == 1
    log = mock_context.logs[0]
    
    # Verify context and level code
    assert log['logContextName'] == 'critical_service'
    assert log['logLevel'] == "WARNING"
    # WARNING level is 30. 30 / 10 = 3
    assert log['logLevelCode'] == 3
    assert log['spanId'] == 'level_span_id'
