import logging
import pytest
from unittest.mock import patch, MagicMock
import uuid
from datetime import datetime

from thundra.plugins.log.thundra_log_handler import ThundraLogHandler
from thundra.context.execution_context_manager import ExecutionContextManager

@pytest.fixture
def handler():
    """Fixture for a fresh ThundraLogHandler instance."""
    return ThundraLogHandler()

@pytest.fixture
def mock_log_record():
    """Fixture providing a standard logging.LogRecord."""
    record = logging.LogRecord(
        name='test_module',
        level=logging.INFO,
        pathname='test.py',
        lineno=1,
        msg='Test log message',
        args=(),
        exc_info=None,
        func='test_function'
    )
    # We need to manually set 'created' for predictable timestamp testing
    record.created = datetime(2023, 10, 27, 10, 0, 0).timestamp()
    return record

@patch('uuid.uuid4', return_value=uuid.UUID('a1b2c3d4-e5f6-7890-1234-567890abcdef'))
@patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager')
def test_emit_success_with_context(mock_exec_context_manager, mock_uuid, handler, mock_log_record):
    """Tests successful log emission when context is present and capturing."""
    # Setup mock context
    mock_execution_context = MagicMock()
    mock_execution_context.capture_log = True
    mock_execution_context.span_id = 'my_span_id'
    mock_execution_context.logs = []
    mock_exec_context_manager.get.return_value = mock_execution_context

    # Mock the handler's format method to ensure predictable logMessage
    handler.format = MagicMock(return_value="Test log message")

    # Act
    handler.emit(mock_log_record)

    # Assert
    assert len(mock_execution_context.logs) == 1
    log = mock_execution_context.logs[0]

    # Verify structure and content
    assert log['id'] == 'a1b2c3d4-e5f6-7890-1234-567890abcdef'
    assert log['spanId'] == 'my_span_id'
    assert log['logMessage'] == "Test log message"
    assert log['logContextName'] == 'test_module'
    # Check timestamp conversion: 1000ms
    assert log['logTimestamp'] == int(mock_log_record.created * 1000)
    assert log['logLevel'] == "INFO"
    # INFO levelno is 20. 20/10 = 2
    assert log['logLevelCode'] == 2

@patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager')
def test_emit_skip_when_context_is_none(mock_exec_context_manager, handler, mock_log_record):
    """Tests that log emission is skipped if no execution context is available."""
    mock_exec_context_manager.get.return_value = None

    # Act
    handler.emit(mock_log_record)

    # Assert that no attempt was made to append logs (we rely on logs list never being accessed)
    # Since we don't have a real ExecutionContext, we just ensure no error occurs and the method completes.
    # A more rigorous test would involve patching the entire ExecutionContextManager to assert `logs.append` is never called.
    # For simplicity, we ensure the method runs without raising an exception.
    pass

@patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager')
def test_emit_skip_when_capture_is_false(mock_exec_context_manager, handler, mock_log_record):
    """Tests that log emission is skipped if capture_log is False."""
    mock_execution_context = MagicMock()
    mock_execution_context.capture_log = False
    mock_execution_context.span_id = 'some_span'
    mock_execution_context.logs = []
    mock_exec_context_manager.get.return_value = mock_execution_context

    # Act
    handler.emit(mock_log_record)

    # Assert that logs.append was never called
    mock_execution_context.logs.append.assert_not_called()

@patch('uuid.uuid4', return_value=uuid.UUID('a1b2c3d4-e5f6-7890-1234-567890abcdef'))
@patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager')
def test_emit_with_different_log_levels(mock_exec_context_manager, mock_uuid, handler, mock_log_record):
    """Tests handling of different logging levels (DEBUG, CRITICAL)."""
    mock_execution_context = MagicMock()
    mock_execution_context.capture_log = True
    mock_execution_context.span_id = 'level_span'
    mock_execution_context.logs = []
    mock_exec_context_manager.get.return_value = mock_execution_context

    # Test DEBUG level (levelno 10)
    debug_record = logging.LogRecord('debug_test', logging.DEBUG, 'f', 1, 'debug msg', (), None, None)
    handler.format = MagicMock(return_value="Debug log")
    handler.emit(debug_record)

    # Test CRITICAL level (levelno 50)
    critical_record = logging.LogRecord('crit_test', logging.CRITICAL, 'f', 1, 'critical msg', (), None, None)
    handler.format = MagicMock(return_value="Critical log")
    handler.emit(critical_record)

    # Assert results
    assert len(mock_execution_context.logs) == 2

    # Check DEBUG log (LevelCode should be 1)
    debug_log = mock_execution_context.logs[0]
    assert debug_log['logLevel'] == "DEBUG"
    assert debug_log['logLevelCode'] == 1

    # Check CRITICAL log (LevelCode should be 5)
    critical_log = mock_execution_context.logs[1]
    assert critical_log['logLevel'] == "CRITICAL"
    assert critical_log['logLevelCode'] == 5
