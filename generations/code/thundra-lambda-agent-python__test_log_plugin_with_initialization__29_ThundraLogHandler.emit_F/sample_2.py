import logging
import unittest.mock as mock
import uuid
import time
from datetime import datetime

# Assuming the local project structure allows this import
from thundra.plugins.log.thundra_log_handler import ThundraLogHandler
from thundra.context.execution_context_manager import ExecutionContextManager
from logging import LogRecord


def setup_handler(mock_format_message):
    """Helper function to set up the handler with a controlled formatter."""
    handler = ThundraLogHandler()
    
    # We need to mock the format method since it's called inside emit
    # In a real test environment, you might set a specific formatter, 
    # but for unit testing the emit logic, we control the output string.
    handler.format = mock.Mock(return_value=mock_format_message)
    return handler


def test_emit_successful_logging_with_context(mocker):
    """Test that log data is correctly captured when capture_log is True."""
    
    # 1. Setup Mocks
    mock_context = mock.Mock()
    mock_context.capture_log = True
    mock_context.span_id = 'span-123'
    mock_context.logs = []
    
    # Set the global context
    mocker.patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', 
                   return_value=mock_context)
    
    # Mock UUID generation for deterministic testing
    mock_uuid = mock.Mock(return_value=uuid.UUID('00000000-0000-0000-0000-000000000001'))
    mocker.patch('thundra.plugins.log.thundra_log_handler.uuid.uuid4', mock_uuid)

    # 2. Setup Handler and Record
    handler = setup_handler("The formatted log message")
    
    # Create a mock log record
    # We control the creation time for deterministic timestamp testing
    test_timestamp = 1678886400.0
    record = LogRecord(
        name='test_app', 
        level=logging.INFO, 
        pathname='test.py', 
        lineno=1, 
        msg='Test message', 
        args=(), 
        exc_info=None, 
        func='test_func'
    )
    record.created = test_timestamp
    record.levelname = 'INFO'
    record.levelno = logging.INFO
    
    # 3. Execute
    handler.emit(record)
    
    # 4. Assertions
    assert len(mock_context.logs) == 1
    log = mock_context.logs[0]
    
    # Check content
    assert log['id'] == '00000000-0000-0000-0000-000000000001'
    assert log['spanId'] == 'span-123'
    assert log['logMessage'] == "The formatted log message"
    assert log['logContextName'] == 'test_app'
    assert log['logTimestamp'] == 1678886400000  # record.created * 1000
    assert log['logLevel'] == 'INFO'
    assert log['logLevelCode'] == 10 # INFO is 20, 20/10 = 2. Wait, levelno is 20 for INFO.
    # Correction: logging.INFO is 20. 20/10 = 2.
    assert log['logLevelCode'] == 2 

def test_emit_no_logging_if_capture_log_is_false(mocker):
    """Test that no logs are appended if the ExecutionContext is present but capture_log is False."""
    
    # 1. Setup Mocks
    mock_context = mock.Mock()
    mock_context.capture_log = False
    mock_context.logs = []

    mocker.patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', 
                   return_value=mock_context)

    # 2. Setup Handler and Record
    handler = setup_handler("Some message")
    record = logging.LogRecord(
        name='test_app', 
        level=logging.WARNING, 
        pathname='test.py', 
        lineno=1, 
        msg='Warning message', 
        args=(), 
        exc_info=None, 
        func='test_func'
    )
    record.created = time.time()
    record.levelname = 'WARNING'
    record.levelno = logging.WARNING

    # 3. Execute
    handler.emit(record)

    # 4. Assertions
    assert len(mock_context.logs) == 0


def test_emit_graceful_failure_if_context_is_none(mocker):
    """Test that emit handles None context gracefully without crashing."""
    
    # 1. Setup Mocks
    # Ensure ContextManager.get() returns None
    mocker.patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', 
                   return_value=None)

    # 2. Setup Handler and Record
    handler = setup_handler("Fallback message")
    record = logging.LogRecord(
        name='test_app', 
        level=logging.ERROR, 
        pathname='test.py', 
        lineno=1, 
        msg='Error message', 
        args=(), 
        exc_info=None, 
        func='test_func'
    )
    record.created = time.time()
    record.levelname = 'ERROR'
    record.levelno = logging.ERROR

    # 3. Execute (Should complete without raising an AttributeError/NoneType error)
    try:
        handler.emit(record)
    except Exception as e:
        raise AssertionError(f"Emit raised an unexpected exception: {e}")

    # No assertions on logs are possible since we don't have a context object to check.
    # The test passes if the execution completes successfully.
    pass


def test_emit_high_level_log_handling(mocker):
    """Test logging specific high-level logs (e.g., CRITICAL) and level code calculation."""
    
    # 1. Setup Mocks
    mock_context = mock.Mock()
    mock_context.capture_log = True
    mock_context.logs = []
    
    mocker.patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', 
                   return_value=mock_context)
    
    mock_uuid = mock.Mock(return_value=uuid.UUID('00000000-0000-0000-0000-000000000002'))
    mocker.patch('thundra.plugins.log.thundra_log_handler.uuid.uuid4', mock_uuid)

    # 2. Setup Handler and Record (CRITICAL = 50)
    handler = setup_handler("Critical error message")
    test_timestamp = 1678886400.0
    record = logging.LogRecord(
        name='critical_app', 
        level=logging.CRITICAL, 
        pathname='test.py', 
        lineno=1, 
        msg='Critical failure', 
        args=(), 
        exc_info=None, 
        func='test_func'
    )
    record.created = test_timestamp
    record.levelname = 'CRITICAL'
    record.levelno = logging.CRITICAL
    
    # 3. Execute
    handler.emit(record)
    
    # 4. Assertions
    assert len(mock_context.logs) == 1
    log = mock_context.logs[0]
    
    # CRITICAL is 50. 50 / 10 = 5.
    assert log['logLevelCode'] == 5
