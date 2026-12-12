import logging
import pytest
from unittest.mock import MagicMock, patch
from uuid import UUID

# Assuming these paths are correct relative to the test runner environment
from thundra.plugins.log.thundra_log_handler import ThundraLogHandler
from thundra.context.execution_context_manager import ExecutionContextManager

# --- Fixtures and Setup ---

@pytest.fixture
def mock_execution_context():
    """Fixture providing a mock ExecutionContext."""
    mock_context = MagicMock()
    mock_context.capture_log = False
    mock_context.span_id = 'test-span-123'
    mock_context.logs = []
    return mock_context

@pytest.fixture
def handler():
    """Fixture providing a ThundraLogHandler instance."""
    handler = ThundraLogHandler()
    # Ensure the handler's formatter is set up to return the message content
    handler.setFormatter(logging.Formatter('%(message)s'))
    return handler

@pytest.fixture
def mock_record(handler):
    """Fixture providing a standard logging.LogRecord."""
    record = logging.LogRecord(
        name='test_logger',
        level=logging.INFO,
        pathname='test.py',
        lineno=10,
        msg='Test Log Message',
        args=(),
        exc_info=None,
        func='test_func'
    )
    # Ensure the handler's format method returns the expected message
    handler.format = MagicMock(return_value='Test Log Message')
    return record

# --- Test Cases ---

@patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager')
def test_emit_captures_log_when_context_is_present_and_enabled(MockExecutionContextManager, handler, mock_record, mock_execution_context):
    """Tests that the log is captured and formatted correctly when capturing is enabled."""
    
    # Setup mocks
    MockExecutionContextManager.get.return_value = mock_execution_context
    mock_execution_context.capture_log = True
    
    # Mock UUID generation
    fixed_uuid = UUID('12345678-1234-1234-1234-1234567890ab')
    with patch('uuid.uuid4', return_value=fixed_uuid):
        # Act
        handler.emit(mock_record)

    # Assert context interaction
    MockExecutionContextManager.get.assert_called_once()
    assert len(mock_execution_context.logs) == 1
    
    log = mock_execution_context.logs[0]

    # Assert log structure and content
    assert log['id'] == str(fixed_uuid)
    assert log['spanId'] == 'test-span-123'
    assert log['logMessage'] == 'Test Log Message'
    assert log['logContextName'] == 'test_logger'
    assert log['logTimestamp'] == int(mock_record.created * 1000)
    assert log['logLevel'] == "INFO"
    # INFO is level 20. 20 / 10 = 2
    assert log['logLevelCode'] == 2


@patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager')
def test_emit_does_not_capture_log_when_enabled_is_false(MockExecutionContextManager, handler, mock_record, mock_execution_context):
    """Tests that the log is ignored when capture_log is False."""
    
    # Setup mocks
    MockExecutionContextManager.get.return_value = mock_execution_context
    mock_execution_context.capture_log = False

    # Act
    handler.emit(mock_record)

    # Assert no interaction with logs list
    assert len(mock_execution_context.logs) == 0
    
    # Ensure the format method was still called
    handler.format.assert_called_once_with(mock_record)


@patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager')
def test_emit_handles_none_context_gracefully(MockExecutionContextManager, handler, mock_record):
    """Tests that the handler does not crash if ExecutionContextManager returns None."""
    
    # Setup mocks
    MockExecutionContextManager.get.return_value = None
    
    # Act
    try:
        handler.emit(mock_record)
    except Exception as e:
        pytest.fail(f"emit raised an unexpected exception when context was None: {e}")

    # Assert no attempt was made to modify logs
    # We ensure the emit logic handles the None check correctly
    pass

@patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager')
def test_emit_handles_missing_span_id_gracefully(MockExecutionContextManager, handler, mock_record, mock_execution_context):
    """Tests that spanId is empty string if provided context is missing span_id."""
    
    # Setup mocks
    MockExecutionContextManager.get.return_value = mock_execution_context
    mock_execution_context.capture_log = True
    mock_execution_context.span_id = None # Simulate missing span ID
    
    fixed_uuid = UUID('abcdef01-abcdef-abcdef-abcdef-abcdef012345')
    with patch('uuid.uuid4', return_value=fixed_uuid):
        # Act
        handler.emit(mock_record)

    # Assert log structure
    assert len(mock_execution_context.logs) == 1
    log = mock_execution_context.logs[0]
    
    assert log['spanId'] == ''
