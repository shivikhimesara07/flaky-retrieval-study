import sys
import mock
import pytest
import time
import traceback
from unittest.mock import MagicMock, patch, call

# Ensure we can import the target function and its dependencies
# We need to patch the dependencies before importing the target, 
# but since the target is complex, we will use patch decorators heavily.

# Mock the epsagon module structure needed for the tests
sys.modules['epsagon'] = MagicMock()
sys.modules['epsagon.wrappers.python_function'] = MagicMock()
sys.modules['epsagon.runners.python_function'] = MagicMock()
sys.modules['epsagon.trace'] = MagicMock()

# Import the target function
from epsagon.wrappers.python_function import wrap_python_function

# Helper function stub (as it's not defined in the provided code)
def collect_container_metadata(metadata):
    pass


@pytest.fixture
def mock_runner():
    """Fixture for a mock PythonRunner instance."""
    return MagicMock()


@patch('epsagon.wrappers.python_function.collect_container_metadata')
@patch('epsagon.wrappers.python_function.time.time')
@patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory')
@patch('epsagon.wrappers.python_function.epsagon.runners.python_function.PythonRunner')
def test_wrap_python_function_success(
    MockPythonRunner, mock_time, mock_trace_factory, mock_collect_metadata
):
    """Test case where the wrapping is successful and the function executes normally."""
    
    mock_runner_instance = MagicMock()
    MockPythonRunner.return_value = mock_runner_instance
    
    def mock_func(*args, **kwargs):
        return "test_result"

    # Execute the wrapped function
    result = wrap_python_function(
        mock_func, (), {}, name="test_resource"
    )

    # Assertions on setup
    MockPythonRunner.assert_called_once()
    mock_trace_factory.set_runner.assert_called_once()
    mock_collect_metadata.assert_called_once()

    # Assertions on execution and cleanup
    assert result == "test_result"
    
    # Check final cleanup steps
    mock_runner_instance.add_json_field.assert_called_once_with(
        'python.function.return_value', "test_result"
    )
    mock_trace_factory.send_traces.assert_called_once()


@patch('epsagon.wrappers.python_function.collect_container_metadata')
@patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory')
@patch('epsagon.wrappers.python_function.epsagon.runners.python_function.PythonRunner')
def test_wrap_python_function_runner_setup_failure_falls_back(
    MockPythonRunner, mock_trace_factory, mock_collect_metadata
):
    """Test case where PythonRunner initialization fails, forcing a direct call to the function."""
    
    # 1. Set the mock runner to raise an exception upon instantiation
    MockPythonRunner.side_effect = IOError("Mocked Runner Failure")
    
    def mock_func(*args, **kwargs):
        return "fallback_result"

    # 2. Execute
    result = wrap_python_function(
        mock_func, (), {}, name="test_resource"
    )

    # 3. Assertions
    # The function executed directly, bypassing tracing setup
    assert result == "fallback_result"
    
    # Check that the setup failed
    MockPythonRunner.assert_called_once()
    mock_trace_factory.set_runner.assert_not_called() # Should fail before this line
    
    # Check that cleanup was skipped
    # Note: Since the setup failed, the runner object was never successfully returned to the wrapper
    # (it would be caught in the first try block).
    # We can't check cleanup steps, but we assert the return value was achieved via the fallback path.


@patch('epsagon.wrappers.python_function.time.time')
@patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory')
@patch('epsagon.wrappers.python_function.epsagon.runners.python_function.PythonRunner')
def test_wrap_python_function_execution_failure_re_raises_exception(
    MockPythonRunner, mock_trace_factory, mock_time
):
    """Test case where the wrapped function raises an exception."""
    
    mock_runner_instance = MagicMock()
    MockPythonRunner.return_value = mock_runner_instance
    
    test_exception = ValueError("Function failed!")
    
    def mock_func(*args, **kwargs):
        raise test_exception

    # Execute and assert exception
    with pytest.raises(ValueError) as excinfo:
        wrap_python_function(mock_func, (), {}, name="test_resource")

    # Assertions on cleanup/handling
    assert str(excinfo.value) == "Function failed!"
    
    # Check that the exception was set on the runner
    mock_runner_instance.set_exception.assert_called_once()
    
    # Check that the exception was re-raised (which is the purpose of the function)
    mock_trace_factory.send_traces.assert_called_once()


@patch('epsagon.wrappers.python_function.time.time')
@patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory')
@patch('epsagon.wrappers.python_function.epsagon.runners.python_function.PythonRunner')
def test_wrap_python_function_json_field_add_failure(
    MockPythonRunner, mock_trace_factory, mock_time
):
    """Test case where adding a JSON field fails, but execution continues to send_traces."""
    
    mock_runner_instance = MagicMock()
    MockPythonRunner.return_value = mock_runner_instance
    
    # Set mock to raise an exception during JSON field addition
    mock_runner_instance.add_json_field.side_effect = TypeError("JSON field fail")
    
    def mock_func(*args, **kwargs):
        return "successful_result"

    # Execute
    result = wrap_python_function(mock_func, (), {}, name="test_resource")

    # Assertions
    assert result == "successful_result"
    
    # Check that the failure was handled internally (no crash)
    # Note: We rely on the internal implementation detail that trace_factory.add_exception is called
    # when the JSON field fails.
    mock_trace_factory.add_exception.assert_called_once()
    
    # Check that trace sending still occurred
    mock_trace_factory.send_traces.assert_called_once()


@patch('epsagon.wrappers.python_function.time.time')
@patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory')
@patch('epsagon.wrappers.python_function.epsagon.runners.python_function.PythonRunner')
def test_wrap_python_function_send_traces_failure_is_ignored(
    MockPythonRunner, mock_trace_factory, mock_time
):
    """Test case where trace sending fails, but the wrapper handles it silently."""
    
    mock_runner_instance = MagicMock()
    MockPythonRunner.return_value = mock_runner_instance
    
    # Set mock to raise an exception during send_traces
    mock_trace_factory.send_traces.side_effect = ConnectionError("Network down")
    
    def mock_func(*args, **kwargs):
        return "successful_result"

    # Execute (should not crash)
    result = wrap_python_function(mock_func, (), {}, name="test_resource")

    # Assertions
    assert result == "successful_result"
    
    # Ensure the function completed successfully despite the network error
    mock_runner_instance.add_json_field.assert_called_once()
    # The crucial test: it ran, failed, and exited gracefully (no unhandled exception)
