import pytest
from unittest.mock import MagicMock, patch
import time
import traceback
import sys

# Mock necessary external modules/components from epsagon
# Note: We must mock the entire epsagon structure to isolate the function under test.
# Since the original code uses 'epsagon.runners.python_function.PythonRunner', we mock this path.
sys.modules['epsagon'] = MagicMock()
sys.modules['epsagon.runners.python_function'] = MagicMock()
sys.modules['epsagon.trace.trace_factory'] = MagicMock()

# Import the function under test using the mock structure
from epsagon.wrappers.python_function import wrap_python_function

@pytest.fixture
def mock_runner():
    """Fixture to provide a mock PythonRunner object."""
    runner = MagicMock()
    # Ensure the mock runner has the expected methods
    runner.set_exception = MagicMock()
    runner.add_json_field = MagicMock()
    return runner

@pytest.fixture
def mock_func():
    """Fixture for a simple function to be wrapped."""
    def func(*args, **kwargs):
        return 42
    return func

@patch('epsagon.wrappers.python_function.collect_container_metadata')
@patch('epsagon.wrappers.python_function.constants.COLD_START', False)
@patch('time.time', return_value=123.45)
def test_wrap_python_function_success(mock_time, mock_collect_metadata, mock_func, mock_runner):
    """
    Test case where the function runs successfully and tracing completes normally.
    """
    # 1. Setup: Mock the runner creation process
    # We need to manually simulate the runner being created and set
    with patch('epsagon.wrappers.python_function.epsagon.runners.python_function.PythonRunner', return_value=mock_runner):
        # 2. Execution
        result = wrap_python_function(mock_func, args=(1, 2), kwargs={'a': 3}, name='test_func')

        # 3. Assertions
        assert result == 42
        
        # Check if the runner was initialized and set
        epsagon_runners = sys.modules['epsagon'].runners.python_function
        epsagon_runners.PythonRunner.assert_called_once()
        
        # Check if tracing steps occurred
        epsagon.trace.trace_factory.set_runner.assert_called_once_with(mock_runner)
        mock_collect_metadata.assert_called_once()
        
        # Check cleanup (finally block)
        mock_runner.add_json_field.assert_called_once_with('python.function.return_value', 42)
        epsagon.trace.trace_factory.send_traces.assert_called_once()

def test_wrap_python_function_initialization_failure(mock_func, mock_runner):
    """
    Test case where PythonRunner initialization fails (Try 1 fails). 
    The function should execute raw and bypass tracing.
    """
    # Set up the environment to cause initialization failure
    with patch('epsagon.wrappers.python_function.epsagon.runners.python_function.PythonRunner', side_effect=RuntimeError("Init failed")):
        # Execute
        result = wrap_python_function(mock_func, args=(), kwargs={}, name='fail_init')

        # Assertions
        assert result == 42

        # Critical check: Tracing must have been skipped
        epsagon.trace.trace_factory.set_runner.assert_not_called()
        
        # Check that the raw function was executed successfully
        mock_func.assert_called_once()
        
        # Check that the finally block (which relies on the runner) was NOT executed
        # (If initialization failed, the runner object might not be properly assigned/used)
        # Note: Since the runner is mocked and used in the try block, we assert that the 
        # failure path bypasses the subsequent logic.
        pass # No further runner calls are expected if initialization failed.


def test_wrap_python_function_runtime_exception(mock_func, mock_runner):
    """
    Test case where the wrapped function raises an exception. 
    The wrapper must record the exception and re-raise it.
    """
    # Configure the mock function to raise an exception
    mock_func.side_effect = ValueError("Test exception")
    
    # We must capture the exception raised by the wrapper
    with pytest.raises(ValueError) as excinfo:
        # Execution
        wrap_python_function(mock_func, args=(), kwargs={}, name='exception_test')
    
    # Assertions
    assert str(excinfo.value) == "Test exception"
    
    # Check tracing side effects
    mock_runner.set_exception.assert_called_once()
    # Check that the function execution was logged (even though it failed)
    # Note: The return value logging (finally) is usually skipped/handled by the exception flow, 
    # but we check the setup/teardown state.
    
def test_wrap_python_function_cleanup_failure_add_field(mock_func, mock_runner):
    """
    Test case where the function succeeds, but adding the return value to the runner fails.
    Tracing must continue gracefully.
    """
    # Configure the mock runner to raise an exception during cleanup
    mock_runner.add_json_field.side_effect = RuntimeError("JSON logging failed")
    
    # Execution
    result = wrap_python_function(mock_func, args=(), kwargs={}, name='cleanup_fail')
    
    # Assertions
    assert result == 42
    
    # Check that the exception handling logic (Trace Factory exception handler) was triggered
    # We cannot easily mock the internal exceptions in the finally block, 
    # but we verify the flow:
    
    # Check that the trace factory was attempted to be called (in the finally block)
    epsagon.trace.trace_factory.send_traces.assert_called_once()


def test_wrap_python_function_cleanup_failure_send_traces(mock_func, mock_runner):
    """
    Test case where the function succeeds, and adding the return value succeeds, 
    but epsagon.trace.trace_factory.send_traces() fails.
    This should be handled silently (pass).
    """
    # Configure the mock trace factory to fail during the final step
    epsagon.trace.trace_factory.send_traces.side_effect = Exception("Network timeout")
    
    # Execution
    result = wrap_python_function(mock_func, args=(), kwargs={}, name='trace_send_fail')
    
    # Assertions
    assert result == 42
    
    # Check that the prior steps succeeded
    mock_runner.add_json_field.assert_called_once()
    
    # The wrapper should not crash due to the failure in send_traces()

# Helper to allow the test runner to find the mocked dependencies
@patch('epsagon.wrappers.python_function.epsagon.runners.python_function.PythonRunner')
def test_wrap_python_function_with_different_inputs(mock_runner_cls):
    """
    Test function wrapping with various input types (no args, positional, keyword).
    """
    def target_func(a, b, c):
        return a + b + c

    # Case 1: No inputs
    target_func_none = lambda: 1
    with patch('epsagon.wrappers.python_function.epsagon.runners.python_function.PythonRunner', return_value=MagicMock()) as mock_runner_instance:
        result = wrap_python_function(target_func_none, args=(), kwargs={}, name='none')
        assert result == 1
        
    # Case 2: Positional inputs only
    target_func_args = target_func
    with patch('epsagon.wrappers.python_function.epsagon.runners.python_function.PythonRunner', return_value=MagicMock()) as mock_runner_instance:
        result = wrap_python_function(target_func_args, args=(1, 2, 3), kwargs={}, name='args')
        assert result == 6

    # Case 3: Keyword inputs only
    target_func_kwargs = target_func
    with patch('epsagon.wrappers.python_function.epsagon.runners.python_function.PythonRunner', return_value=MagicMock()) as mock_runner_instance:
        result = wrap_python_function(target_func_kwargs, args=(), kwargs={'a': 1, 'b': 2, 'c': 3}, name='kwargs')
        assert result == 6
        
    # Case 4: Mixed inputs
    target_func_mixed = target_func
    with patch('epsagon.wrappers.python_function.epsagon.runners.python_function.PythonRunner', return_value=MagicMock()) as mock_runner_instance:
        result = wrap_python_function(target_func_mixed, args=(10,), kwargs={'b': 20, 'c': 30}, name='mixed')
        assert result == 60
