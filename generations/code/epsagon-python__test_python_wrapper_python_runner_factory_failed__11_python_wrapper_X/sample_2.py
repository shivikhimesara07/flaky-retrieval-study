import pytest
from unittest import mock
import functools

# Assuming the tests are run in an environment where epsagon modules are accessible
from epsagon.wrappers.python_function import python_wrapper
from epsagon import trace_factory

# --- Mocks Setup ---

# Mock the trace context object
trace_mock = mock.MagicMock()

# We need to mock wrap_python_function as it's the target functionality being wrapped
# We will patch it globally for these tests
@mock.patch('epsagon.wrappers.python_function.wrap_python_function')
@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    side_effect=lambda: trace_mock
)
def test_python_wrapper_execution_flow(mock_get_trace, mock_wrap_python_function):
    """Tests the full execution path: trace preparation -> wrapper call -> function execution."""
    
    # Setup the mock return value for the wrapped function
    expected_return = "wrapped result"
    mock_wrap_python_function.return_value = expected_return

    # Case: Simple decorator (@python_wrapper)
    @python_wrapper
    def target_func(*args, **kwargs):
        return "original result"

    # Execute the wrapped function
    result = target_func(1, 2)

    # Assertions
    assert result == expected_return
    
    # 1. Trace preparation must happen
    trace_mock.prepare.assert_called_once()
    
    # 2. The underlying wrapper function must be called correctly
    mock_wrap_python_function.assert_called_once_with(
        target_func, args=(1, 2), kwargs={}, name=None
    )

@mock.patch('epsagon.wrappers.python_function.wrap_python_function')
@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    side_effect=lambda: trace_mock
)
def test_python_wrapper_with_name_arg(mock_get_trace, mock_wrap_python_function):
    """Tests that the 'name' keyword argument is correctly captured and passed."""
    
    mock_wrap_python_function.return_value = "success"

    # Case: Decorator with name (@python_wrapper(name='my-resource'))
    @python_wrapper(name='my-resource')
    def target_func(*args, **kwargs):
        pass

    # Execute the wrapped function
    result = target_func()

    # Assertions
    assert result == "success"
    
    # 1. Trace preparation must happen
    trace_mock.prepare.assert_called_once()
    
    # 2. The underlying wrapper function must be called with the correct name
    mock_wrap_python_function.assert_called_once_with(
        target_func, args=(), kwargs={}, name='my-resource'
    )

@mock.patch('epsagon.wrappers.python_function.wrap_python_function')
@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    side_effect=lambda: trace_mock
)
def test_python_wrapper_function_metadata_preserved(mock_get_trace, mock_wrap_python_function):
    """Tests that functools.wraps correctly preserves function metadata."""
    
    mock_wrap_python_function.return_value = "success"

    @python_wrapper
    def target_func():
        pass
    
    # Check metadata preservation
    assert target_func.__name__ == "target_func"
    assert target_func.__doc__ == "Test function with docstring."

    # Add a docstring to ensure the wrapper captured it
    target_func.__doc__ = "Test function with docstring."
    
    # Re-run the check (in a real test suite, we might wrap the function again, 
    # but for this test, we verify the structure of the closure)
    
    # We verify the closure structure retains the original function's metadata
    # We must call the wrapper function itself to get the decorated function reference
    decorated_func = target_func
    assert decorated_func.__name__ == "target_func"

@mock.patch('epsagon.wrappers.python_function.wrap_python_function')
@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    side_effect=lambda: trace_mock
)
def test_python_wrapper_factory_usage(mock_get_trace, mock_wrap_python_function):
    """Tests the scenario where @python_wrapper is used as a factory, passing a function later."""
    
    # The wrapper returns a function that takes the actual target function
    wrapper_factory = python_wrapper
    
    def target_func():
        return 42
    
    # Apply the factory to the function
    decorated_func = wrapper_factory(target_func)
    
    # Execute the decorated function
    result = decorated_func()

    # Assertions
    assert result == "success" # Mocked return value
    
    # 1. Trace preparation must happen
    trace_mock.prepare.assert_called_once()
    
    # 2. The underlying wrapper function must be called correctly
    mock_wrap_python_function.assert_called_once_with(
        target_func, args=(), kwargs={}, name=None
    )
