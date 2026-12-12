import pytest
import mock
from functools import wraps
from unittest import mock

# Import the function under test
from epsagon.wrappers.python_function import python_wrapper

# Mock necessary dependencies from epsagon
# Since we are only testing the wrapper logic, we mock the external systems.
mock_trace_factory = mock.MagicMock()
mock_trace_instance = mock.MagicMock()
mock_trace_instance.prepare = mock.Mock()

# Mock the internal function that performs the actual wrapping and execution
mock_wrap_python_function = mock.MagicMock()

# Patch the dependencies globally for the test module
@mock.patch('epsagon.trace.trace_factory', mock_trace_factory)
@mock.patch('epsagon.wrappers.python_function.wrap_python_function', mock_wrap_python_function)
def test_python_wrapper_standard_decorator_usage(mock_wrap_func, mock_trace_factory):
    """Test standard use case: @python_wrapper."""
    
    # Setup trace factory to return our mocked trace instance
    mock_trace_factory.get_or_create_trace.return_value = mock_trace_instance

    # Define a dummy function
    def dummy_func():
        pass

    # Apply the wrapper
    wrapped_func = python_wrapper(dummy_func)

    # Run the wrapped function
    result = wrapped_func()

    # Assertions
    mock_trace_factory.get_or_create_trace.assert_called_once()
    mock_trace_instance.prepare.assert_called_once()
    
    # Verify the core execution function was called correctly
    mock_wrap_func.assert_called_once_with(
        dummy_func, (), {}, name=None
    )
    
    assert result == mock_wrap_func.return_value

@mock.patch('epsagon.trace.trace_factory', mock_trace_factory)
@mock.patch('epsagon.wrappers.python_function.wrap_python_function', mock_wrap_python_function)
def test_python_wrapper_with_name_argument(mock_wrap_func, mock_trace_factory):
    """Test use case with explicit 'name' keyword argument."""
    
    mock_trace_factory.get_or_create_trace.return_value = mock_trace_instance

    # Define a dummy function
    def dummy_func():
        pass

    # Apply the wrapper with a name
    wrapped_func = python_wrapper(name='my-custom-resource')(dummy_func)

    # Run the wrapped function
    wrapped_func()

    # Assertions
    mock_trace_factory.get_or_create_trace.assert_called_once()
    mock_trace_instance.prepare.assert_called_once()

    # Verify that the 'name' was passed correctly to the runner
    mock_wrap_func.assert_called_once_with(
        dummy_func, (), {}, name='my-custom-resource'
    )

@mock.patch('epsagon.trace.trace_factory', mock_trace_factory)
@mock.patch('epsagon.wrappers.python_function.wrap_python_function', mock_wrap_python_function)
def test_python_wrapper_explicitly_passing_function(mock_wrap_func, mock_trace_factory):
    """Test use case when passing the function explicitly: python_wrapper(func)."""

    mock_trace_factory.get_or_create_trace.return_value = mock_trace_instance

    # Define a dummy function
    def dummy_func():
        pass

    # Apply the wrapper by calling python_wrapper(func)
    wrapped_func = python_wrapper(dummy_func)

    # Run the wrapped function
    wrapped_func()

    # Assertions
    mock_trace_factory.get_or_create_trace.assert_called_once()
    mock_trace_instance.prepare.assert_called_once()

    # Verify the function was passed correctly
    mock_wrap_func.assert_called_once_with(
        dummy_func, (), {}, name=None
    )

@mock.patch('epsagon.trace.trace_factory', mock_trace_factory)
@mock.patch('epsagon.wrappers.python_function.wrap_python_function', mock_wrap_python_function)
def test_python_wrapper_handles_function_arguments(mock_wrap_func, mock_trace_factory):
    """Test that arguments and kwargs are correctly passed through the wrapper."""
    
    mock_trace_factory.get_or_create_trace.return_value = mock_trace_instance

    def dummy_func(a, b, c=3):
        return a + b

    # Apply the wrapper
    wrapped_func = python_wrapper(dummy_func)
    
    # Run the wrapped function with arguments
    wrapped_func(1, 2, c=4)

    # Assertions
    mock_trace_factory.get_or_create_trace.assert_called_once()
    mock_trace_instance.prepare.assert_called_once()

    # Verify that arguments are passed correctly to the runner
    # Note: args=(1, 2), kwargs={'c': 4}
    mock_wrap_func.assert_called_once_with(
        dummy_func, (1, 2), {'c': 4}, name=None
    )

@mock.patch('epsagon.trace.trace_factory', mock_trace_factory)
@mock.patch('epsagon.wrappers.python_function.wrap_python_function', mock_wrap_python_function)
def test_python_wrapper_preserves_metadata(mock_wrap_func, mock_trace_factory):
    """Test that @functools.wraps is correctly applied."""
    
    mock_trace_factory.get_or_create_trace.return_value = mock_trace_instance

    def dummy_func(x):
        pass
    
    # Capture original metadata
    original_name = dummy_func.__name__
    original_docstring = dummy_func.__doc__

    # Apply the wrapper
    wrapped_func = python_wrapper(dummy_func)

    # Assertions
    assert wrapped_func.__name__ == original_name
    assert wrapped_func.__doc__ == original_docstring

@mock.patch('epsagon.trace.trace_factory', mock_trace_factory)
@mock.patch('epsagon.wrappers.python_function.wrap_python_function', mock_wrap_python_function)
def test_python_wrapper_handles_non_callable_first_arg(mock_wrap_func, mock_trace_factory):
    """
    Test that if the first argument is not callable, the wrapper is returned
    without executing the function (it should return the inner wrapper itself).
    This prevents unexpected behavior if the decorator is misused.
    """
    
    mock_trace_factory.get_or_create_trace.return_value = mock_trace_instance

    def dummy_func():
        pass

    # Pass an integer instead of a function
    wrapped_func = python_wrapper(5)
    
    # Ensure the wrapper function is returned, but the execution path is skipped
    assert wrapped_func is not dummy_func
    
    # Check that the runner was never called
    mock_wrap_func.assert_not_called()
    mock_trace_instance.prepare.assert_not_called()
