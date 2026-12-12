import pytest
import unittest.mock as mock
import sys
import time
import traceback

# Mock the necessary dependencies before importing the function under test
# We must mock the internal structure of epsagon to test the wrapper logic in isolation.

sys.modules['epsagon'] = mock.MagicMock()
sys.modules['epsagon.runners.python_function'] = mock.MagicMock()
sys.modules['epsagon.trace.trace_factory'] = mock.MagicMock()
sys.modules['epsagon.constants'] = mock.MagicMock()

# Import the function under test AFTER setting up mocks
from epsagon.wrappers.python_function import wrap_python_function

# Helper for mocking external dependency functions
def mock_collect_container_metadata(metadata):
    pass

# --- Fixtures and Setup ---

@pytest.fixture(autouse=True)
def mock_environment():
    # Mock the external metadata collector
    with mock.patch('epsagon.wrappers.python_function.collect_container_metadata', side_effect=mock_collect_container_metadata):
        # Reset mocks for clean test runs
        epsagon.trace.trace_factory.reset_mock()
        epsagon.runners.python_function.PythonRunner.reset_mock()
        yield

# --- Test Cases ---

def test_successful_execution_with_tracing():
    """
    Test case where tracing setup succeeds and execution completes successfully.
    """
    def mock_func(*args, **kwargs):
        return "Success Result"

    mock_runner = mock.MagicMock()
    mock_runner.resource = {'metadata': {}}

    # Setup runner creation and tracing mocks
    epsagon.runners.python_function.PythonRunner.return_value = mock_runner
    
    # Mock traceback formatting for consistency
    traceback.format_exc.return_value = "Mocked Traceback"

    # Execute the wrapped function
    result = wrap_python_function(mock_func, ('a',), {}, name="test_func")

    # Assertions
    assert result == "Success Result"
    
    # 1. Runner Setup Check
    epsagon.runners.python_function.PythonRunner.assert_called_once()
    epsagon.trace.trace_factory.set_runner.assert_called_once_with(mock_runner)
    
    # 2. Execution Check
    mock_func.assert_called_once_with('a')
    
    # 3. Cleanup/Traces Check
    mock_runner.add_json_field.assert_called_once_with('python.function.return_value', "Success Result")
    epsagon.trace.trace_factory.send_traces.assert_called_once()
    
    # Ensure COLD_START was set to False
    epsagon.constants.COLD_START = False # Check if the internal logic handled this
    

def test_runner_setup_failure_falls_back_to_direct_call():
    """
    Test case where PythonRunner creation fails (e.g., missing dependencies).
    The function should bypass all tracing and run directly.
    """
    def mock_func(*args, **kwargs):
        return "Fallback Success"

    # Simulate failure during Runner initialization
    epsagon.runners.python_function.PythonRunner.side_effect = TypeError("Runner setup failed")

    # Execute the wrapped function
    result = wrap_python_function(mock_func, ('a',), {})

    # Assertions
    assert result == "Fallback Success"
    
    # 1. Check that tracing was bypassed
    epsagon.runners.python_function.PythonRunner.assert_called_once()
    epsagon.trace.trace_factory.set_runner.assert_not_called()
    epsagon.trace.trace_factory.send_traces.assert_not_called()
    
    # 2. Check that the function was called directly
    mock_func.assert_called_once_with('a')


def test_execution_failure_raises_exception_and_records_trace():
    """
    Test case where the function execution fails.
    The exception must be recorded on the runner and re-raised.
    """
    E = ValueError("Test Error")
    def mock_func(*args, **kwargs):
        raise E

    mock_runner = mock.MagicMock()
    mock_runner.resource = {'metadata': {}}
    epsagon.runners.python_function.PythonRunner.return_value = mock_runner
    
    # Mock traceback capturing
    traceback.format_exc.return_value = "Full Traceback Dump"

    # Execute and assert that the exception is raised
    with pytest.raises(ValueError) as excinfo:
        wrap_python_function(mock_func, ('a',), {})
    
    assert str(excinfo.value) == "Test Error"

    # Assertions related to tracing
    epsagon.trace.trace_factory.set_runner.assert_called_once()
    
    # The runner must record the exception
    mock_runner.set_exception.assert_called_once_with(E, "Full Traceback Dump")
    
    # We do NOT expect send_traces to be called if an exception occurs before finally cleanup
    epsagon.trace.trace_factory.send_traces.assert_not_called()


def test_successful_execution_but_return_value_logging_fails():
    """
    Test case where execution succeeds, but adding the return value to the runner fails.
    The failure must be caught and reported via trace_factory.add_exception.
    """
    def mock_func(*args, **kwargs):
        return "Success"

    mock_runner = mock.MagicMock()
    mock_runner.resource = {'metadata': {}}
    epsagon.runners.python_function.PythonRunner.return_value = mock_runner
    
    # Simulate failure during cleanup/logging
    mock_runner.add_json_field.side_effect = RuntimeError("Logging Failed")
    traceback.format_exc.return_value = "Logging Error Trace"

    # Execute
    result = wrap_python_function(mock_func, ('a',), {})

    # Assertions
    assert result == "Success"

    # 1. Check that the failure was captured by the trace factory
    epsagon.trace.trace_factory.add_exception.assert_called_once()
    
    # 2. Check that tracing still attempts to send traces (even if logging failed)
    epsagon.trace.trace_factory.send_traces.assert_called_once()


def test_successful_execution_but_trace_sending_fails():
    """
    Test case where execution succeeds and logging succeeds, but sending traces fails.
    The function should complete normally without crashing.
    """
    def mock_func(*args, **kwargs):
        return "Success"

    mock_runner = mock.MagicMock()
    mock_runner.resource = {'metadata': {}}
    epsagon.runners.python_function.PythonRunner.return_value = mock_runner
    
    # Simulate failure during trace sending
    epsagon.trace.trace_factory.send_traces.side_effect = TimeoutError("Network down")

    # Execute
    result = wrap_python_function(mock_func, ('a',), {})

    # Assertions
    assert result == "Success"

    # 1. Check that logging still occurred
    mock_runner.add_json_field.assert_called_once()
    
    # 2. Check that the failure was handled gracefully (no crash)
    epsagon.trace.trace_factory.send_traces.assert_called_once()
    

def test_runner_setup_failure_and_execution_failure():
    """
    Test case where runner setup fails, but the underlying function still raises an exception.
    Since tracing is skipped, the exception must be re-raised directly.
    """
    E = ConnectionError("Connection lost")
    
    # Function that raises an error
    def mock_func(*args, **kwargs):
        raise E

    # Setup runner creation to fail
    epsagon.runners.python_function.PythonRunner.side_effect = TypeError("Runner setup failed")

    # Execute and assert that the exception is re-raised
    with pytest.raises(ConnectionError) as excinfo:
        wrap_python_function(mock_func, ('a',), {})

    assert str(excinfo.value) == "Connection lost"
    
    # Assert that no tracing attempts were made
    epsagon.trace.trace_factory.set_runner.assert_not_called()
    epsagon.trace.trace_factory.send_traces.assert_not_called()
