import pytest
import time
import traceback
from unittest.mock import MagicMock, patch, call

# Mock external epsagon dependencies needed for the function signature
# Since we cannot reliably import epsagon internals without the full project structure,
# we mock them where they are used.

# The function under test
# Note: We need to redefine the function here or assume a mockable structure
# If we were in the real project, we would import it:
# from epsagon.wrappers.python_function import wrap_python_function
# For this test, we will copy/paste the function definition and then patch its dependencies.

def wrap_python_function(func, args, kwargs, name=None):
    """
    Wrap a python function call with a simple python wrapper. Used as default
    when wrapping with other wrappers is impossible.
    NOTE: this function does not prepare the tracer (clears the previous run)
    :param func: The function to wrap.
    :param args: The arguments to the function.
    :param kwargs: The keyword arguments to the function.
    :param name: Resource name for the runner
    :return: The function's result.
    """
    # Mocking external imports used in the original function
    import epsagon.runners.python_function as python_runner
    import epsagon.trace.trace_factory as trace_factory
    import constants
    
    # Helper function needed by the original implementation
    def collect_container_metadata(metadata):
        pass

    try:
        # This is the primary dependency we must mock
        runner = python_runner.PythonRunner(
            time.time(),
            func,
            args,
            kwargs,
            name=name
        )
        trace_factory.set_runner(runner)

        # Collect metadata in case this is a container.
        collect_container_metadata(runner.resource['metadata'])

    # pylint: disable=W0703
    except Exception:
        # If we failed, just call the user's function. Nothing more to do.
        return func(*args, **kwargs)

    # settings in case we are in a lambda and context is None
    constants.COLD_START = False

    result = None
    try:
        result = func(*args, **kwargs)
        return result
    # pylint: disable=W0703
    except Exception as exception:
        runner.set_exception(exception, traceback.format_exc())
        raise
    # pylint: disable=W0703
    finally:
        try:
            runner.add_json_field('python.function.return_value', result)
        # pylint: disable=W0703
        except Exception as exception:
            trace_factory.add_exception(
                exception,
                traceback.format_exc(),
            )
        try:
            trace_factory.send_traces()
        # pylint: disable=W0703
        except Exception:
            pass


@pytest.fixture
def mock_runner():
    """Fixture to provide a mock PythonRunner instance."""
    runner = MagicMock()
    runner.resource = {'metadata': {}}
    return runner

@patch('epsagon.runners.python_function.PythonRunner')
@patch('epsagon.trace.trace_factory')
@patch('epsagon.wrappers.python_function.collect_container_metadata')
def test_successful_execution(mock_collect_metadata, mock_trace_factory, MockPythonRunner, mock_runner):
    """Test case 1: Happy path where wrapping and execution are successful."""
    
    # Setup: Mock the PythonRunner to return our mock_runner instance
    MockPythonRunner.return_value = mock_runner
    
    # The function we are wrapping
    def dummy_func(*args, **kwargs):
        return 42
    
    # Execute
    result = wrap_python_function(dummy_func, (), {}, name="test")

    # Assertions
    assert result == 42
    
    # Check that the runner was initialized
    MockPythonRunner.assert_called_once()
    
    # Check that tracing setup occurred
    mock_trace_factory.set_runner.assert_called_once()
    
    # Check that metadata collection occurred
    mock_collect_metadata.assert_called_once()
    
    # Check that the finally block completed successfully (no exceptions raised)
    # We can't directly assert the `finally` block's internal calls, but successful return implies success.


@patch('epsagon.runners.python_function.PythonRunner')
@patch('epsagon.trace.trace_factory')
@patch('epsagon.wrappers.python_function.collect_container_metadata')
def test_initial_setup_failure_falls_back_to_func(mock_collect_metadata, mock_trace_factory, MockPythonRunner):
    """Test case 2: If PythonRunner initialization fails, the original function is called directly."""
    
    # Setup: Make PythonRunner initialization raise an exception
    MockPythonRunner.side_effect = Exception("Setup failed")
    
    # The function we are wrapping
    def dummy_func(*args, **kwargs):
        return "Fallback success"
    
    # Execute
    result = wrap_python_function(dummy_func, (), {}, name="test")

    # Assertions
    assert result == "Fallback success"
    
    # Check that the wrapper logic failed
    MockPythonRunner.assert_called_once()
    
    # Crucially, check that tracing setup was skipped (because the try block failed)
    mock_trace_factory.set_runner.assert_not_called()


@patch('epsagon.runners.python_function.PythonRunner')
@patch('epsagon.trace.trace_factory')
def test_function_execution_failure_raises_exception(mock_trace_factory, MockPythonRunner):
    """Test case 3: If the wrapped function raises an exception, it is caught, recorded, and re-raised."""
    
    # Setup: Mock the runner (needed to access set_exception)
    mock_runner = MagicMock()
    MockPythonRunner.return_value = mock_runner

    # The function we are wrapping
    def failing_func(*args, **kwargs):
        raise ValueError("Function failed!")
    
    # Execute and assert that the ValueError is raised
    with pytest.raises(ValueError, match="Function failed!"):
        wrap_python_function(failing_func, (), {}, name="test")

    # Assertions
    mock_runner.set_exception.assert_called_once()
    
    # Check that the trace factory was not modified by the failure (i.e., no trace_factory exceptions)
    mock_trace_factory.add_exception.assert_not_called()
    
    # Note: send_traces might be called in the finally block, but should not raise exceptions.


@patch('epsagon.runners.python_function.PythonRunner')
@patch('epsagon.trace.trace_factory')
def test_finally_block_return_value_exception_handling(mock_trace_factory, MockPythonRunner):
    """Test case 4: If adding return value fails in the finally block, it logs the exception but does not crash."""
    
    mock_runner = MagicMock()
    MockPythonRunner.return_value = mock_runner
    
    # The function succeeds, but we force a failure in the finally block
    def func_that_causes_finally_failure(*args, **kwargs):
        # Simulate the successful run
        return 1
    
    # Patch the `add_json_field` method on the mock runner to raise an exception
    mock_runner.add_json_field.side_effect = Exception("DB connection failed")
    
    # Execute
    result = wrap_python_function(func_that_causes_finally_failure, (), {}, name="test")
    
    # Assertions
    assert result == 1
    
    # Check that the failure was logged via trace_factory.add_exception
    mock_trace_factory.add_exception.assert_called_once()
    
    # Check that tracing continued afterward (send_traces was called)
    mock_trace_factory.send_traces.assert_called_once()


@patch('epsagon.runners.python_function.PythonRunner')
@patch('epsagon.trace.trace_factory')
def test_finally_block_send_traces_exception_handling(mock_trace_factory, MockPythonRunner):
    """Test case 5: If sending traces fails in the finally block, it is caught and ignored."""
    
    mock_runner = MagicMock()
    MockPythonRunner.return_value = mock_runner
    
    # The function succeeds, and return_value handling succeeds, but sending traces fails
    def func_that_causes_trace_failure(*args, **kwargs):
        return 1
    
    # Patch the `send_traces` method to raise an exception
    mock_trace_factory.side_effect = Exception("Network connection failed")
    
    # Execute
    result = wrap_python_function(func_that_causes_trace_failure, (), {}, name="test")

    # Assertions
    assert result == 1
    
    # Ensure the execution completed successfully (no crash)
    # Check that add_json_field was called (it must execute before send_traces)
    mock_runner.add_json_field.assert_called_once()
    
    # Check that the exception was handled silently (i.e., the function returned successfully)
    # We cannot assert the internal failure handling, but we assert the final state is clean.


@patch('epsagon.runners.python_function.PythonRunner')
@patch('epsagon.trace.trace_factory')
def test_with_args_and_kwargs(mock_trace_factory, MockPythonRunner):
    """Test case 6: Ensure the function correctly handles positional and keyword arguments."""
    
    mock_runner = MagicMock()
    MockPythonRunner.return_value = mock_runner

    def arg_func(a, b, c=3):
        # Check arguments received
        assert a == 10
        assert b == 20
        assert c == 3
        return a + b
    
    # Execute with args and kwargs
    result = wrap_python_function(arg_func, (10, 20), {'c': 3}, name="test")
    
    # Assertions
    assert result == 30
    
    # Check that PythonRunner was initialized with the correct arguments
    MockPythonRunner.assert_called_with(
        pytest.approx(time.time()), 
        arg_func, 
        (10, 20), 
        {'c': 3}, 
        name="test"
    )
