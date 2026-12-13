import pytest
import time
import traceback
from unittest.mock import MagicMock, patch

# Assuming the project structure allows this import
from epsagon.wrappers.python_function import wrap_python_function

# Mock the entire epsagon module structure needed for testing
# We must mock all dependencies that wrap_python_function relies on
@pytest.fixture(autouse=True)
def mock_epsagon(monkeypatch):
    # Mock the tracer factory
    mock_trace_factory = MagicMock()
    mock_trace_factory.add_exception = MagicMock()
    mock_trace_factory.send_traces = MagicMock()

    # Mock the runner
    mock_runner = MagicMock()

    # Mock the PythonRunner class
    MockPythonRunner = MagicMock(spec=["__init__", "set_exception", "add_json_field"])
    # Set up the mock instance that is created inside wrap_python_function
    mock_runner_instance = MockPythonRunner.return_value
    mock_runner_instance.resource = {'metadata': {}} # Ensure resource structure exists

    # Mock the internal function that collects metadata
    def mock_collect_container_metadata(metadata):
        pass

    # Patch the necessary modules/functions
    monkeypatch.setattr("epsagon.runners.python_function.PythonRunner", MockPythonRunner)
    monkeypatch.setattr("epsagon.trace.trace_factory", mock_trace_factory)
    monkeypatch.setattr("epsagon.wrappers.python_function.collect_container_metadata", mock_collect_container_metadata)
    # Patch constants.COLD_START to ensure the execution path is predictable
    monkeypatch.setattr("epsagon.wrappers.python_function.constants", MagicMock(COLD_START=False))

    return mock_trace_factory, mock_runner_instance


def test_wrap_python_function_success(mock_epsagon):
    """Test case where the wrapper successfully runs and returns the result."""
    mock_trace_factory, mock_runner = mock_epsagon
    
    # Define a simple function
    def my_func(*args, **kwargs):
        return 42

    args = (1, 2)
    kwargs = {'c': 3}
    
    result = wrap_python_function(my_func, args, kwargs, name="test_func")
    
    # Assertions
    assert result == 42
    
    # Check initialization
    mock_runner.__init__.assert_called_once()
    
    # Check execution
    assert my_func.call_count == 1 # (This check is implicitly done by the function logic, but we verify the flow)
    
    # Check cleanup
    mock_runner.add_json_field.assert_called_once_with('python.function.return_value', 42)
    mock_trace_factory.send_traces.assert_called_once()


def test_wrap_python_function_initialization_failure_falls_back_to_func(mock_epsagon):
    """
    Test case where PythonRunner initialization fails (e.g., import error, setup issue).
    The function should fall back and call the original function directly.
    """
    mock_trace_factory, _ = mock_epsagon
    
    # We need to force the PythonRunner constructor to raise an exception
    with patch("epsagon.wrappers.python_function.PythonRunner", side_effect=Exception("Init failure")):
        def my_func(*args, **kwargs):
            return "direct_result"

        args = ()
        kwargs = {}
        
        # Execute
        result = wrap_python_function(my_func, args, kwargs)
        
        # Assertions
        assert result == "direct_result"
        
        # Check that trace factory methods were NOT called
        mock_trace_factory.send_traces.assert_not_called()


def test_wrap_python_function_execution_failure_re_raises(mock_epsagon):
    """
    Test case where the function execution raises an exception.
    The wrapper must catch it, set the exception on the runner, and re-raise it.
    """
    mock_trace_factory, mock_runner = mock_epsagon
    
    def my_func(*args, **kwargs):
        raise ValueError("Execution failed")

    args = ()
    kwargs = {}
    
    # Assert that the specific exception is raised
    with pytest.raises(ValueError, match="Execution failed"):
        wrap_python_function(my_func, args, kwargs)
    
    # Check runner state updates
    mock_runner.set_exception.assert_called_once()
    
    # Check that cleanup (finally block) still attempts to run (though the exception prevents normal flow)
    # Since the exception happens before the finally block, we check if the final state was updated
    # Note: The finally block runs even after re-raising the exception.
    # We check if add_json_field was called with 'None' (the result is None when exception occurs)
    mock_runner.add_json_field.assert_called_once_with('python.function.return_value', None)
    
    # Check if trace sending was attempted
    mock_trace_factory.send_traces.assert_called_once()


def test_wrap_python_function_cleanup_return_value_failure(mock_epsagon):
    """
    Test case where adding the return value to the runner fails.
    This should not stop the process; it should log the error via trace_factory.
    """
    mock_trace_factory, mock_runner = mock_epsagon

    # Make the runner.add_json_field method raise an exception
    mock_runner.add_json_field.side_effect = Exception("Metadata write failed")
    
    def my_func():
        return 10
    
    # Execute (this should succeed and return 10)
    result = wrap_python_function(my_func, (), {})
    
    assert result == 10
    
    # Check that the trace factory received the secondary exception
    mock_trace_factory.add_exception.assert_called_once()
    
    # Check that trace sending still occurred
    mock_trace_factory.send_traces.assert_called_once()


def test_wrap_python_function_trace_sending_failure(mock_epsagon):
    """
    Test case where the final call to epsagon.trace.trace_factory.send_traces() fails.
    This should be silently caught and ignored.
    """
    mock_trace_factory, mock_runner = mock_epsagon

    # Make the trace sending method raise an exception
    mock_trace_factory.send_traces.side_effect = Exception("Network error")

    def my_func():
        return 1
    
    # Execute (this should succeed and return 1)
    result = wrap_python_function(my_func, (), {})

    assert result == 1
    
    # Check that the function completed successfully despite the final error
    assert result == 1
    # We confirm the function didn't crash due to the trace sending error


def test_wrap_python_function_with_kwargs_and_args(mock_epsagon):
    """Test case ensuring arguments (args and kwargs) are correctly passed."""
    mock_trace_factory, mock_runner = mock_epsagon
    
    def my_func(a, b, c=1):
        return a + b + c
    
    a_val = 5
    b_val = 10
    c_val = 2
    
    # Call the wrapper
    result = wrap_python_function(my_func, (a_val,), {'b': b_val, 'c': c_val})
    
    assert result == 17
    
    # Note: Since we cannot inspect the internal call to my_func directly, 
    # we rely on the functional correctness of the wrapper based on the result.
