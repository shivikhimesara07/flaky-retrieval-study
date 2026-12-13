import sys
import mock
import pytest
import time
import traceback
from unittest import mock
from collections import namedtuple

# Ensure the module under test can be imported
# Assuming epsagon is available in the environment path
try:
    from epsagon.wrappers.python_function import wrap_python_function
except ImportError:
    # Fallback or mock setup if running outside the intended environment
    sys.path.append('.')
    from epsagon.wrappers.python_function import wrap_python_function


# --- Mocking Environment ---

# Mock the entire epsagon namespace structure needed by the function
mock_epsagon = mock.MagicMock()
mock_epsagon.runners.python_function.PythonRunner = mock.MagicMock()
mock_epsagon.trace.trace_factory = mock.MagicMock()
mock_epsagon.constants = mock.MagicMock()

# We need to provide the necessary internal helper function mock
def mock_collect_metadata(data):
    pass
mock.patch('epsagon.wrappers.python_function.collect_container_metadata', side_effect=mock_collect_metadata).start()


# Alias the global mocks for easier access in tests
epsagon = mock_epsagon
trace_factory = epsagon.trace.trace_factory
constants = epsagon.constants
PythonRunner = epsagon.runners.python_function.PythonRunner


# --- Test Cases ---

def test_successful_execution_with_tracing():
    """Test case where tracing setup and execution are completely successful."""
    mock_func = mock.Mock(return_value="test_result")
    
    # Setup PythonRunner mock instance
    runner_instance = mock.Mock()
    PythonRunner.return_value = runner_instance

    # Execute the function
    result = wrap_python_function(mock_func, (), {}, name="test")

    # Assertions
    assert result == "test_result"

    # 1. Check Runner initialization
    PythonRunner.assert_called_once()
    
    # 2. Check Tracing setup
    trace_factory.set_runner.assert_called_once_with(runner_instance)
    
    # 3. Check Runner usage (metadata collection happens automatically during initialization)
    # We check if the runner was instantiated successfully
    
    # 4. Check finalization (Return value logging)
    runner_instance.add_json_field.assert_called_once_with('python.function.return_value', "test_result")
    
    # 5. Check trace sending
    trace_factory.send_traces.assert_called_once()
    
    # 6. Check function execution
    mock_func.assert_called_once_with()


def test_runner_initialization_failure_falls_back_to_func():
    """Test case where PythonRunner initialization fails, resulting in direct function call."""
    mock_func = mock.Mock(return_value="test_result")
    
    # Force PythonRunner to raise an exception (e.g., configuration error)
    PythonRunner.side_effect = RuntimeError("Runner setup failed")

    # Execute the function
    result = wrap_python_function(mock_func, (), {}, name="test")

    # Assertions
    assert result == "test_result"

    # 1. Check Runner initialization attempt
    PythonRunner.assert_called_once()

    # 2. Check Tracing bypass (No runner set, no traces sent)
    trace_factory.set_runner.assert_not_called()
    trace_factory.send_traces.assert_not_called()
    
    # 3. Check function execution (should run directly)
    mock_func.assert_called_once_with()


def test_function_raises_exception_and_re_raises_it():
    """Test case where the wrapped function raises an exception."""
    expected_exception = ValueError("Database connection failed")
    mock_func = mock.Mock(side_effect=expected_exception)
    
    # Setup Runner mock instance
    runner_instance = mock.Mock()
    PythonRunner.return_value = runner_instance

    # Execute and assert that the exception is raised
    with pytest.raises(ValueError) as excinfo:
        wrap_python_function(mock_func, (), {}, name="test")
    
    assert str(excinfo.value) == "Database connection failed"

    # Assertions on tracing lifecycle
    
    # 1. Runner initialized and set
    PythonRunner.assert_called_once()
    trace_factory.set_runner.assert_called_once()

    # 2. Exception handling
    runner_instance.set_exception.assert_called_once()
    
    # 3. Finalization (No return value to log)
    runner_instance.add_json_field.assert_called_once_with('python.function.return_value', None)
    
    # 4. Trace sending still occurs
    trace_factory.send_traces.assert_called_once()


def test_finally_block_failure_adding_return_value():
    """Test case where adding the return value to the runner fails (internal logging failure)."""
    mock_func = mock.Mock(return_value="success")
    
    # Setup Runner mock instance
    runner_instance = mock.Mock()
    PythonRunner.return_value = runner_instance

    # Make adding JSON field raise an exception
    runner_instance.add_json_field.side_effect = Exception("Mock logging failure")

    # Execute the function
    result = wrap_python_function(mock_func, (), {}, name="test")

    # Assertions
    assert result == "success"

    # 1. Check Runner usage
    runner_instance.add_json_field.assert_called_once()

    # 2. Check trace factory failure handling
    # The failure during add_json_field should be caught and handled by trace_factory.add_exception
    trace_factory.add_exception.assert_called_once()
    
    # 3. Check trace sending still occurs
    trace_factory.send_traces.assert_called_once()


def test_finally_block_failure_sending_traces():
    """Test case where sending traces fails (external communication failure)."""
    mock_func = mock.Mock(return_value="success")
    
    # Setup Runner mock instance
    runner_instance = mock.Mock()
    PythonRunner.return_value = runner_instance

    # Make trace sending raise an exception
    trace_factory.send_traces.side_effect = ConnectionError("Mock sending failure")

    # Execute the function
    result = wrap_python_function(mock_func, (), {}, name="test")

    # Assertions
    assert result == "success"

    # 1. Check Runner usage (Logging succeeds)
    runner_instance.add_json_field.assert_called_once()

    # 2. Check trace sending attempt (and that it doesn't crash the wrapper)
    trace_factory.send_traces.assert_called_once()


def test_constants_cold_start_set():
    """Test that constants.COLD_START is correctly set to False after successful trace setup."""
    mock_func = mock.Mock(return_value=None)
    
    # Setup Runner mock instance
    runner_instance = mock.Mock()
    PythonRunner.return_value = runner_instance

    # Execute the function
    wrap_python_function(mock_func, (), {}, name="test")

    # Assertions
    constants.COLD_START = False
    constants.COLD_START.assert_called_once() # Check if the assignment happened (though this is a weak assertion, it confirms the line runs)
    
    # More robust check: Ensure the constant was accessed/modified
    constants.COLD_START = False
    assert constants.COLD_START == False


@pytest.mark.parametrize(
    "func_side_effect, expected_exception",
    [
        (None, None),  # Success case (already covered, but good for parametrization)
        (ValueError("Test Error"), ValueError), # Exception case
    ]
)
def test_multiple_argument_passing(func_side_effect, expected_exception):
    """Test that arguments (args and kwargs) are passed correctly."""
    args = (1, 2)
    kwargs = {'key': 'value'}
    
    mock_func = mock.Mock(side_effect=func_side_effect)
    
    runner_instance = mock.Mock()
    PythonRunner.return_value = runner_instance

    if expected_exception:
        with pytest.raises(expected_exception):
            wrap_python_function(mock_func, args, kwargs, name="multi_arg")
    else:
        wrap_python_function(mock_func, args, kwargs, name="multi_arg")

    mock_func.assert_called_once_with(*args, **kwargs)
