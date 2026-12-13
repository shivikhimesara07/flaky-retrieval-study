import pytest
import logging
import uuid
from unittest.mock import MagicMock, patch
from logging import LogRecord

# Import the class under test
from thundra.plugins.log.thundra_log_handler import ThundraLogHandler

# Assuming ExecutionContextManager is available for setup, even if mocked
# We need to mock this heavily to isolate the handler logic
from thundra.context.execution_context_manager import ExecutionContextManager 

@pytest.fixture
def handler():
    """Fixture for a fresh ThundraLogHandler instance."""
    handler = ThundraLogHandler()
    # Ensure the handler's format method is predictable for testing
    handler.format = MagicMock(return_value="TEST_MESSAGE")
    return handler

@pytest.fixture
def mock_record():
    """Fixture for a mock LogRecord."""
    record = LogRecord('test_name', logging.INFO, '', 0, 'Test log message', None, None, None)
    record.created = 1678886400.123  # Timestamp for testing
    record.levelno = logging.INFO
    record.name = 'test_handler'
    return record

@patch('uuid.uuid4')
@patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager')
def test_emit_successful_logging(mock_ecm, mock_uuid, handler, mock_record):
    """Tests that log is successfully captured and appended when context is available and capture_log is True."""
    
    # Setup mocks
    mock_context = MagicMock()
    mock_context.span_id = 'test-span'
    mock_context.capture_log = True
    mock_context.logs = []

    mock_ecm.get.return_value = mock_context
    mock_uuid.return_value = uuid.UUID('a1b2c3d4-e5f6-7890-abcd-ef1234567890')

    # Act
    handler.emit(mock_record)

    # Assert context interactions
    mock_ecm.get.assert_called_once()
    mock_context.logs.append.assert_called_once()

    # Assert the structure of the appended log
    assert len(mock_context.logs) == 1
    log = mock_context.logs[0]

    assert log['id'] == 'a1b2c3d4-e5f6-7890-abcd-ef1234567890'
    assert log['spanId'] == 'test-span'
    assert log['logMessage'] == "TEST_MESSAGE"
    assert log['logContextName'] == 'test_handler'
    assert log['logTimestamp'] == 1678886400123  # 1000 * created time
    assert log['logLevel'] == "INFO"
    # INFO level is 20, 20/10 = 2
    assert log['logLevelCode'] == 2


@patch('uuid.uuid4')
@patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager')
def test_emit_skips_logging_when_capture_log_is_false(mock_ecm, mock_uuid, handler, mock_record):
    """Tests that no log is appended if execution_context.capture_log is False."""
    
    # Setup mocks
    mock_context = MagicMock()
    mock_context.span_id = 'test-span'
    mock_context.capture_log = False  # Key condition
    mock_context.logs = []

    mock_ecm.get.return_value = mock_context
    
    # Act
    handler.emit(mock_record)

    # Assert context interactions
    mock_context.logs.append.assert_not_called()
    assert len(mock_context.logs) == 0


@patch('uuid.uuid4')
@patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager')
def test_emit_skips_logging_when_context_is_none(mock_ecm, mock_uuid, handler, mock_record):
    """Tests that no log is appended if execution_context is None."""
    
    # Setup mocks
    mock_ecm.get.return_value = None  # Key condition

    # Act
    handler.emit(mock_record)

    # Assert context interactions
    assert mock_ecm.get.called
    # Since context is None, logs.append should never be called
    assert len(mock_ecm.get.return_value.logs) == 0 # Safety check (though the check should prevent access)
    # We specifically check that the log list was never accessed/modified
    # Note: Since the code checks `if execution_context and execution_context.capture_log`, we only need to ensure nothing was added.
    
    # A better assertion check: Ensure the logs attribute was never accessed in a way that would modify state
    mock_context = mock_ecm.get.return_value
    mock_context.logs = []
    handler.emit(mock_record)
    # Since mock_context is None, the check `if execution_context` prevents any access.
    # No specific assertion is needed if we trust the short-circuiting logic, but we ensure no side effects occurred.
    pass


@patch('uuid.uuid4')
@patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager')
def test_emit_with_different_log_level_and_span_id(mock_ecm, mock_uuid, handler, mock_record):
    """Tests handling of different log levels and customized span IDs."""
    
    # Setup mocks
    mock_context = MagicMock()
    mock_context.span_id = 'special-span-id'
    mock_context.capture_log = True
    mock_context.logs = []

    # Update record to be a WARNING level (levelno 30)
    record_warning = LogRecord('test_name', logging.WARNING, '', 0, 'Warning log', None, None, None)
    record_warning.created = 1678886400.500
    record_warning.levelno = logging.WARNING
    record_warning.name = 'another_handler'
    
    mock_ecm.get.return_value = mock_context
    mock_uuid.return_value = uuid.UUID('ffffffff-ffff-ffff-ffff-ffffffffffff')

    # Act
    handler.emit(record_warning)

    # Assert
    assert len(mock_context.logs) == 1
    log = mock_context.logs[0]

    assert log['spanId'] == 'special-span-id'
    assert log['logLevel'] == "WARNING"
    # WARNING level is 30, 30/10 = 3
    assert log['logLevelCode'] == 3
    assert log['logContextName'] == 'another_handler'
    assert log['logTimestamp'] == 1678886400500
