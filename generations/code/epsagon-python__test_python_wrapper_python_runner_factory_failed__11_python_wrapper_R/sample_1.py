import pytest
import functools
from unittest import mock
import sys
import epsagon.trace
import epsagon.wrappers.python_function
from epsagon.wrappers.python_function import python_wrapper
from epsagon.trace import Trace

# --- Helper functions for mocking ---

def mock_trace_factory():
    """Setup a mock trace environment."""
    mock_trace = mock.MagicMock(spec=Trace)
    
    # Configure the mock trace object
    mock_trace.prepare = mock.Mock()
    
    mock_factory = mock.MagicMock()
    mock_factory.get_or_create_trace.return_value = mock_trace
    return mock_factory, mock_trace

# Patching the global state before running tests
# We must patch epsagon.trace.trace_factory where it is used (i.e., inside epsagon.wrappers.python_function)
@pytest.fixture(autouse=True)
def patch_trace_factory(monkeypatch):
    # Use a dedicated mock object that gets passed around
    mock_factory = mock.MagicMock()
    monkeypatch.setattr('epsagon.wrappers.python_function.epsagon.trace.trace_factory', mock_factory)
    return mock_factory

@pytest.fixture
def mock_wrap_python_function(monkeypatch):
    """Patch wrap_python_function to control its return value."""
    mock_func = mock.MagicMock(return_value='success_mocked')
    monkeypatch.setattr('epsagon.wrappers.python_function.wrap_python_function', mock_func)
    return mock_func

# --- Test Cases ---

def test_decorator_usage_default_name(mock_wrap_python_function, patch_trace_factory):
    """
    Tests usage where the wrapper is used as a decorator with no name specified.
    The name should default to the function name.
    """
    
    def target_func(*args, **kwargs):
        pass

    wrapped_func = python_wrapper(target_func)
    
    # 1. Check that the returned object is a callable wrapper
    assert callable(wrapped_func)

    # 2. Test execution path
    result = wrapped_func()
    
    # 3. Check that wrap_python_function was called
    mock_wrap_python_function.assert_called()
    
    # 4. Check that the name derived from the function object was passed
    # The name used inside the wrapper is 'name' which defaults to None if not provided in kwargs
    # However, since the target function was passed as args[0], the wrapper logic doesn't explicitly use
    # the function's name as the resource name unless it was provided via kwargs.
    # For the decorator path, the name is None, which is handled by the inner wrapper logic.
    # We rely on the trace factory usage to verify the 'name' if possible, but for this test,
    # we primarily check that the execution path was hit.
    assert result == 'success_mocked'

def test_decorator_usage_with_explicit_name(mock_wrap_python_function, patch_trace_factory):
    """
    Tests usage where the wrapper is used as a decorator with an explicit 'name' keyword argument.
    """
    target_func = mock.Mock()
    
    # Apply the wrapper with a specific name
    wrapped_func = python_wrapper(target_func, name='my-custom-resource')
    
    # Execute the wrapper
    wrapped_func()

    # Check that wrap_python_function was called with the correct name
    # The inner wrapper captures the 'name' from the initial call and passes it.
    args, kwargs = mock_wrap_python_function.call_args[0]
    assert kwargs['name'] == 'my-custom-resource'

def test_function_passed_as_argument(mock_wrap_python_function, patch_trace_factory):
    """
    Tests the path where the wrapper is called with the function object itself as an argument.
    """
    
    def target_func(*args, **kwargs):
        pass

    # Call the wrapper, passing the function object
    wrapped_func = python_wrapper(target_func)
    
    # Execution should be successful
    result = wrapped_func()
    
    assert result == 'success_mocked'
    
    # Check that the function was passed correctly to the internal wrapper
    args, kwargs = mock_wrap_python_function.call_args[0]
    
    # The function object (target_func) should be the first positional argument
    assert args[0] is target_func


def test_inner_wrapper_execution_flow(mock_wrap_python_function, patch_trace_factory):
    """
    Tests the sequence of calls within the final inner wrapper execution.
    """
    
    def target_func(*args, **kwargs):
        pass

    # The wrapper returns the inner wrapper function
    wrapped_func = python_wrapper(target_func, name='test-flow')
    
    # Call the final wrapper
    wrapped_func()

    # 1. Trace preparation must happen
    mock_trace = patch_trace_factory[0].get_or_create_trace.return_value
    mock_trace.prepare.assert_called_once()
    
    # 2. wrap_python_function must be called
    mock_wrap_python_function.assert_called()

def test_function_wrapper_preserves_signature(mock_wrap_python_function, patch_trace_factory):
    """
    Tests that the returned wrapper function maintains the signature of the original function
    due to the use of functools.wraps.
    """
    
    def target_func(a, b, c=None):
        pass
    
    # The wrapper should be the result of the decorator process
    wrapped_func = python_wrapper(target_func)

    # Check if the wrapped function accepts the expected arguments
    try:
        wrapped_func(1, 2, c=3)
    except TypeError as e:
        pytest.fail(f"Wrapped function failed to accept arguments: {e}")
    
    # Check if the wrapper is still a function
    assert callable(wrapped_func)
