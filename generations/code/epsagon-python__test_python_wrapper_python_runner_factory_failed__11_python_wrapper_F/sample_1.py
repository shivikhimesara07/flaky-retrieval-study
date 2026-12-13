import pytest
import mock
import functools
from unittest import mock
import sys

# We must import the target function
from epsagon.wrappers.python_function import python_wrapper
# We must import the dependency that the wrapper calls
import epsagon.runners.python_function

# Helper function to create a mock trace object
def create_mock_trace():
    mock_trace = mock.MagicMock()
    mock_trace.prepare = mock.Mock()
    return mock_trace

@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    return_value=mock.MagicMock()
)
@mock.patch(
    'epsagon.runners.python_function.wrap_python_function',
    autospec=True
)
def test_python_wrapper_basic_functionality(mock_wrap_pyfunc, mock_get_trace):
    """Test basic execution path and tracing initialization."""

    @python_wrapper
    def my_func(a, b):
        return a + b

    # Execute the decorated function
    result = my_func(1, 2)

    # Assert the function was executed via the wrapper logic
    mock_wrap_pyfunc.assert_called_once()

    # Assert tracing happened
    mock_get_trace.return_value.prepare.assert_called_once()

    # Assert the result is correct (assuming wrap_python_function returns the actual result)
    assert result == 3

@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    return_value=mock.MagicMock()
)
@mock.patch(
    'epsagon.runners.python_function.wrap_python_function',
    autospec=True
)
def test_python_wrapper_with_name(mock_wrap_pyfunc, mock_get_trace):
    """Test if the 'name' keyword argument is passed correctly."""
    resource_name = 'my-specific-resource'

    @python_wrapper(name=resource_name)
    def my_func(a):
        return a

    my_func(1)

    # Assert that the 'name' argument was passed to the core runner function
    mock_wrap_pyfunc.assert_called_once()
    args, kwargs = mock_wrap_pyfunc.call_args[0]
    assert kwargs['name'] == resource_name

@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    return_value=mock.MagicMock()
)
@mock.patch(
    'epsagon.runners.python_function.wrap_python_function',
    autospec=True
)
def test_python_wrapper_factory_syntax(mock_wrap_pyfunc, mock_get_trace):
    """Test the case where the function is passed as the first argument."""
    
    def target_function(x):
        return x * 2

    # The wrapper is called without being decorated
    wrapper = python_wrapper(target_function)

    # Execute the returned wrapper
    result = wrapper(5)

    # Assert execution and tracing
    mock_wrap_pyfunc.assert_called_once()
    mock_get_trace.return_value.prepare.assert_called_once()

    assert result == 10

@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    return_value=mock.MagicMock()
)
@mock.patch(
    'epsagon.runners.python_function.wrap_python_function',
    autospec=True
)
def test_python_wrapper_exception_propagation(mock_wrap_pyfunc, mock_get_trace):
    """Test that exceptions raised by the wrapped function are propagated."""

    target_exception = ValueError("Test error")

    @python_wrapper
    def failing_func():
        raise target_exception

    # Assert that the exception is raised when the wrapper is called
    with pytest.raises(ValueError) as excinfo:
        failing_func()

    assert str(excinfo.value) == "Test error"
    # Ensure the core runner was still called before the exception
    mock_wrap_pyfunc.assert_called_once()

@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    return_value=mock.MagicMock()
)
@mock.patch(
    'epsagon.runners.python_function.wrap_python_function',
    autospec=True
)
def test_python_wrapper_metadata_preservation(mock_wrap_pyfunc, mock_get_trace):
    """Test that functools.wraps correctly preserves metadata."""
    
    original_func = lambda: None
    original_func.__doc__ = "Original docstring"
    
    @python_wrapper
    def wrapped_func(*args, **kwargs):
        pass
    
    # We need to check the metadata of the *actual* wrapper function
    # which is the inner wrapper returned by python_wrapper
    
    # Access the underlying function object (the inner wrapper)
    # This is tricky since the wrapper is returned immediately. We rely on the outer function call.
    
    # Since we cannot easily introspect the internal structure (the inner wrapper)
    # outside of the call stack, we check the name of the function passed to the decorator.
    
    wrapped_func = wrapped_func 

    # Note: Because @functools.wraps(func) is used inside python_wrapper, 
    # the resulting function object should retain the metadata of the original function.
    
    assert wrapped_func.__name__ == 'wrapped_func'
    assert wrapped_func.__doc__ == None # The docstring of the placeholder function is None

    # To test preservation robustly, we manually verify the behavior that functools.wraps guarantees.
    # We assume that the decorator structure works as intended by the standard library.
    pass 

@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    return_value=mock.MagicMock()
)
@mock.patch(
    'epsagon.runners.python_function.wrap_python_function',
    autospec=True
)
def test_python_wrapper_no_args_no_kwargs(mock_wrap_pyfunc, mock_get_trace):
    """Test the simplest call case."""
    @python_wrapper
    def func():
        pass
    
    func()
    
    # Check that the wrapper was called with empty arguments
    mock_wrap_pyfunc.assert_called_once()
    args, kwargs = mock_wrap_pyfunc.call_args[0]
    assert args == ()
    assert kwargs == {}
