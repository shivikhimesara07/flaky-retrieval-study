import pytest
from unittest import mock
import time
import traceback
import sys

# Since we are testing a specific module, we need to import the function and its dependencies.
# We must patch the dependencies inside the module where they are used.
from epsagon.wrappers.python_function import wrap_python_function

# Mocking the necessary components that are used inside wrap_python_function
# We assume the structure of epsagon is available for patching.

@pytest.fixture
def mock_runner():
    """Fixture to provide a mock PythonRunner object."""
    runner = mock.Mock()
    runner.resource = {'metadata': {}}
    return runner

@pytest.fixture
def mock_trace_factory():
    """Fixture to mock the epsagon.trace.trace_factory."""
    mock_factory = mock.MagicMock()
    return mock_factory

@pytest.fixture(autouse=True)
def mock_dependencies(mock_runner, mock_trace_factory):
    """Patch all external dependencies used by wrap_python_function."""
    # Patch PythonRunner
    with mock.patch('epsagon.wrappers.python_function.epsagon.runners.python_function.PythonRunner') as MockPythonRunner:
        # Set the side effect of PythonRunner to return our mock_runner
        MockPythonRunner.return_value = mock_runner
        # Patch epsagon.trace.trace_factory
        with mock.patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory', mock_trace_factory) as MockTraceFactory:
            # Patch time.time()
            with mock.patch('epsagon.wrappers.python_function.time') as MockTime:
                # Patch collect_container_metadata (assuming it's defined/imported somewhere)
                # Since its source isn't provided, we must mock it at the module level.
                with mock.patch('epsagon.wrappers.python_function.collect_container_metadata') as mock_collect_metadata:
                    yield mock_runner, mock_trace_factory, MockPythonRunner, mock_collect_metadata

def test_wrap_python_function_success(mock_dependencies):
    """Test case where the function executes successfully and traces are handled normally."""
    mock_runner, mock_trace_factory, MockPythonRunner, mock_collect_metadata = mock_dependencies

    def mock_func(a, b):
        return a + b

    args = (1, 2)
    kwargs = {}
    result = wrap_python_function(mock_func, args, kwargs, name="test_func")

    # Assertions on execution flow
    assert result == 3

    # Assertions on tracing setup
    MockPythonRunner.assert_called_once()
    mock_trace_factory.set_runner.assert_called_once()
    mock_collect_metadata.assert_called_once()

    # Assertions on tracing teardown (finally block)
    # 1. Add return value
    mock_runner.add_json_field.assert_called_with('python.function.return_value', 3)
    # 2. Send traces
    mock_trace_factory.send_traces.assert_called_once()

def test_wrap_python_function_initial_setup_failure_fallback(mock_dependencies):
    """
    Test case where PythonRunner creation or metadata collection fails.
    The function should fall back and execute the original function.
    """
    mock_runner, mock_trace_factory, MockPythonRunner, mock_collect_metadata = mock_dependencies

    def mock_func(a):
        return a * 2

    # Force the runner creation to raise an exception (e.g., a dependency error)
    MockPythonRunner.side_effect = RuntimeError("Runner failed to initialize")

    args = (5,)
    kwargs = {}

    # Execute
    result = wrap_python_function(mock_func, args, kwargs)

    # Assertions on fallback execution
    assert result == 10  # The original function was called (5 * 2)

    # Assertions on trace setup (Initial attempt was made)
    MockPythonRunner.assert_called_once()
    # Check that trace methods were NOT called after the failure path
    mock_trace_factory.set_runner.assert_not_called()
    mock_collect_metadata.assert_not_called()

def test_wrap_python_function_execution_exception_re_raised(mock_dependencies):
    """
    Test case where the wrapped function itself raises an exception.
    The runner must be updated, and the exception must be re-raised.
    """
    mock_runner, mock_trace_factory, MockPythonRunner, mock_collect_metadata = mock_dependencies

    def mock_func(a):
        if a == 1:
            raise ValueError("Function failed deliberately")
        return 1

    args = (1,)
    kwargs = {}

    # Assert that the function call raises the expected exception
    with pytest.raises(ValueError, match="Function failed deliberately"):
        wrap_python_function(mock_func, args, kwargs)

    # Assertions on tracing teardown (Error handling path)
    # 1. Runner must be set with exception
    mock_runner.set_exception.assert_called_once()
    # 2. Trace sending should still happen after setting the exception
    mock_trace_factory.send_traces.assert_called_once()

def test_wrap_python_function_return_value_serialization_failure(mock_dependencies):
    """
    Test case where adding the return value to the runner fails (e.g., serialization error).
    The program should handle the exception gracefully and continue to send traces.
    """
    mock_runner, mock_trace_factory, MockPythonRunner, mock_collect_metadata = mock_dependencies

    def mock_func(a):
        return a

    args = (1,)
    kwargs = {}

    # Force the 'finally' block serialization step to fail
    mock_runner.add_json_field.side_effect = TypeError("Serialization failure")

    # Execute (should not raise, but handle the internal error)
    result = wrap_python_function(mock_func, args, kwargs)

    # Assertions
    assert result == 1
    
    # Check that the failure in 'add_json_field' did not stop the process
    # Trace sending must still be attempted
    mock_trace_factory.send_traces.assert_called_once()


def test_wrap_python_function_trace_sending_failure(mock_dependencies):
    """
    Test case where trace_factory.send_traces() fails (e.g., network issues).
    The program should catch the exception and continue gracefully (i.e., do nothing more).
    """
    mock_runner, mock_trace_factory, MockPythonRunner, mock_collect_metadata = mock_dependencies

    def mock_func(a):
        return a

    args = (1,)
    kwargs = {}

    # Force the 'finally' block trace sending to fail
    mock_trace_factory.send_traces.side_effect = ConnectionError("Network down")

    # Execute (should not raise, as the exception is caught in the final try/except)
    result = wrap_python_function(mock_func, args, kwargs)

    # Assertions
    assert result == 1
    # Check that the function completed successfully (i.e., did not crash)


def test_wrap_python_function_zero_arguments_success(mock_dependencies):
    """Test case where the wrapped function accepts zero arguments."""
    mock_runner, mock_trace_factory, MockPythonRunner, mock_collect_metadata = mock_dependencies

    def mock_func():
        return True

    args = ()
    kwargs = {}
    result = wrap_python_function(mock_func, args, kwargs)

    assert result is True
    
    # Ensure the function was called correctly
    # (This is harder to assert directly, but the successful return implies it ran)
    mock_runner.add_json_field.assert_called_once()
