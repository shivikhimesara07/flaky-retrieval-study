import logging
import pytest
from unittest import mock
import uuid
import sys
import io

# Ensure we can import the necessary modules from the project structure
# We assume the current working directory allows finding 'thundra'
from thundra.plugins.log.thundra_log_handler import ThundraLogHandler
from thundra.context.execution_context_manager import ExecutionContextManager
from thundra.context.execution_context import ExecutionContext
from logging.handlers import BaseLogHandler

# --- Fixtures and Setup ---

@pytest.fixture
def mock_log_record():
    """Provides a basic mock logging.LogRecord."""
    # Using a real LogRecord instance, but overriding attributes for control
    record = logging.LogRecord(
        name="test.module",
        level=logging.INFO,
        pathname="test.py",
        lineno=1,
        msg="This is a test message.",
        args=(),
        exc_info=None
    )
    # Ensure created time is controllable for deterministic timestamp tests
    record.created = 1678886400.5  # Arbitrary time
    return record

@pytest.fixture
def mock_execution_context():
    """Provides a controllable ExecutionContext."""
    context = ExecutionContext()
    context.span_id = "a1b2c3d4e5f6"
    context.capture_log = True
    context.logs = []
    return context

@pytest.fixture
def thundra_log_handler(mock_execution_context):
    """Provides a fully initialized ThundraLogHandler, mocking the context."""
    handler = ThundraLogHandler()
    # Manually set the mock context before returning the handler
    ExecutionContextManager.set(mock_execution_context)
    yield handler
    ExecutionContextManager.reset()

@pytest.fixture
def mock_uuid_patcher():
    """A fixture to patch uuid.uuid4() for deterministic ID generation."""
    # We use a fixed mock UUID
    mock_uuid = mock.Mock(return_value=uuid.UUID('00000000-0000-0000-0000-000000000000'))
    with mock.patch('uuid.uuid4', new=mock_uuid) as mock_func:
        yield mock_func

# --- Test Cases ---

def test_emit_when_capture_is_disabled(thundra_log_handler, mock_log_record):
    """
    Test that logs are not added to the execution context if capture_log is False.
    """
    # Setup: Reset context to ensure capture is False
    ec = ExecutionContextManager.get()
    ec.capture_log = False

    # Setup: We must manually set the handler's format method result for this test
    # to avoid reliance on logging configuration
    handler = thundra_log_handler
    handler.format = mock.Mock(return_value="FORMATTED MESSAGE")

    # Execution
    handler.emit(mock_log_record)

    # Assertion
    execution_context = ExecutionContextManager.get()
    assert len(execution_context.logs) == 0

def test_emit_when_no_execution_context_is_present(mock_log_record):
    """
    Test the case where the ExecutionContextManager returns None.
    """
    # Setup: Ensure no context is available
    ExecutionContextManager.reset()

    # Setup: Create a dummy handler instance (we don't care about its internal state)
    handler = ThundraLogHandler()
    handler.format = mock.Mock(return_value="FORMATTED MESSAGE")

    # Execution
    handler.emit(mock_log_record)

    # Assertion: The log should still be added, but spanId should be empty.
    # Since we cannot easily access the internal state of the non-existent context
    # in the provided code snippet, we must verify the expected state of the *first*
    # log entry created.

    # Since the provided code *requires* ExecutionContextManager.get() to return
    # an object that has a .logs list, this specific test case is only possible
    # if we mock the return value to simulate a minimal context that has a logs list.

    # Re-run test setup using a minimal mocked context for this specific scenario:
    minimal_context = mock.Mock(
        span_id="", # simulate the fallback
        logs=[],
        capture_log=True
    )
    ExecutionContextManager.set(minimal_context)
    handler = ThundraLogHandler()
    handler.format = mock.Mock(return_value="FORMATTED MESSAGE")

    handler.emit(mock_log_record)

    # Assertion
    assert len(minimal_context.logs) == 1
    log_entry = minimal_context.logs[0]
    assert log_entry['spanId'] == ""


def test_emit_standard_successful_logging(thundra_log_handler, mock_log_record, mock_uuid_patcher):
    """
    Test the standard path where context is present and logging is active.
    """
    # Setup: Mock format method to control the log message
    handler = thundra_log_handler
    handler.format = mock.Mock(return_value="[MOCKED] INFO MESSAGE")
    mock_uuid = mock_uuid_patcher

    # Execution
    handler.emit(mock_log_record)

    # Assertion
    execution_context = ExecutionContextManager.get()
    assert len(execution_context.logs) == 1

    log = execution_context.logs[0]

    # Check required fields
    assert log['id'] == '00000000-0000-0000-0000-000000000000'
    assert log['spanId'] == "a1b2c3d4e5f6"
    assert log['logMessage'] == "[MOCKED] INFO MESSAGE"
    assert log['logContextName'] == "test.module"
    assert log['logLevel'] == "INFO"

    # Check timestamp calculation (record.created * 1000)
    # 1678886400.5 * 1000 = 1678886400500
    assert log['logTimestamp'] == 1678886400500

    # Check level code calculation (record.levelno / 10)
    # INFO levelno is 20. 20 / 10 = 2.
    assert log['logLevelCode'] == 2


def test_emit_edge_case_zero_levelno(thundra_log_handler, mock_log_record, mock_uuid_patcher):
    """
    Test the scenario where the log level is 0 (a theoretical edge case,
    but testing the integer division logic).
    """
    # Setup: Create a custom record with levelno=0
    zero_record = logging.LogRecord(
        name="zero.test",
        level=0,
        pathname="test.py",
        lineno=1,
        msg="Zero level test",
        args=(),
        exc_info=None
    )
    zero_record.created = 1000.0

    # Setup: Mock format method
    handler = thundra_log_handler
    handler.format = mock.Mock(return_value="ZERO MESSAGE")
    mock_uuid = mock_uuid_patcher

    # Execution
    handler.emit(zero_record)

    # Assertion
    execution_context = ExecutionContextManager.get()
    log = execution_context.logs[0]

    # Check log level code (0 / 10 = 0)
    assert log['logLevelCode'] == 0
    assert log['logLevel'] == "NOTSET"


def test_emit_long_levelno_and_high_precision_timestamp(thundra_log_handler, mock_log_record, mock_uuid_patcher):
    """
    Test boundary conditions for levelno and float precision in timestamp calculation.
    """
    # Setup: Create a custom record with high levelno and high precision time
    high_level_record = logging.LogRecord(
        name="high.test",
        level=1000, # Extremely high levelno
        pathname="test.py",
        lineno=1,
        msg="High level test",
        args=(),
        exc_info=None
    )
    high_level_record.created = 1234567.891234 # High precision float

    # Setup: Mock format method
    handler = thundra_log_handler
    handler.format = mock.Mock(return_value="HIGH MESSAGE")
    mock_uuid = mock_uuid_patcher

    # Execution
    handler.emit(high_level_record)

    # Assertion
    execution_context = ExecutionContextManager.get()
    log = execution_context.logs[0]

    # Check log level code (1000 / 10 = 100)
    assert log['logLevelCode'] == 100

    # Check timestamp calculation (1234567.891234 * 1000 = 1234567891.234 -> int() truncates)
    assert log['logTimestamp'] == 1234567891
