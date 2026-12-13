import pytest
import mock
from functools import wraps
from unittest.mock import MagicMock

# Import the function under test
from epsagon.wrappers.python_function import python_wrapper

# Mock the external dependencies required by python_wrapper
# 1. Mock the trace factory
mock_trace_factory = MagicMock()
mock_trace_instance = MagicMock()
mock_trace_factory.get_or_create_trace.return_value = mock_trace_instance

# 2. Mock the core function execution wrapper
# We assume wrap_python_function is imported from epsagon.wrappers.python_function
# The function under test calls this wrapper.
mock_wrap_python_function = MagicMock()

# Patch these globally for the test module
@mock.patch('epsagon.trace.trace_factory', mock_trace_factory)
@mock.patch('epsagon.wrappers.python_function.wrap_python_function', mock_wrap_python_function)
def test_python_wrapper_simple_decorator(monkeypatch):
    """Test usage of python_wrapper as a simple decorator."""
    
    # Setup the function
    @python_wrapper
    def my_func(a, b):
        return a + b

    # Execute the wrapped function
    result = my_func(10, 20)

    # Assertions
    assert result == 30
    
    # Check if tracing was initialized
    mock_trace_instance.prepare.assert_called_once()
    
    # Check if the core execution wrapper was called
    mock_wrap_python_function.assert_called_once_with(
        my_func, (10, 20), {}, name=None
    )

def test_python_wrapper_with_explicit_name(monkeypatch):
    """Test usage of python_wrapper with an explicit name argument."""
    
    resource_name = 'my-custom-resource'
    
    # Setup the function
    @python_wrapper(name=resource_name)
    def my_func(a):
        return a * 2

    # Execute the wrapped function
    result = my_func(5)

    # Assertions
    assert result == 10
    
    # Check if tracing was initialized
    mock_trace_instance.prepare.assert_called_once()
    
    # Check if the core execution wrapper was called with the correct name
    mock_wrap_python_function.assert_called_once_with(
        my_func, (5,), {}, name=resource_name
    )

def test_python_wrapper_factory_usage_with_name(monkeypatch):
    """Test calling python_wrapper as a factory with a name argument."""
    
    resource_name = 'factory-resource'
    
    # Usage: @python_wrapper(name='X') -> wrapper_factory
    # Then apply the wrapper manually: wrapper_factory(my_func)
    wrapper_factory = python_wrapper(name=resource_name)
    
    def my_func(a):
        return a * 2

    wrapped_func = wrapper_factory(my_func)
    
    # Execute the wrapped function
    result = wrapped_func(5)

    # Assertions
    assert result == 10
    
    # Check if tracing was initialized
    mock_trace_instance.prepare.assert_called_once()
    
    # Check if the core execution wrapper was called with the correct name
    mock_wrap_python_function.assert_called_once_with(
        my_func, (5,), {}, name=resource_name
    )

def test_python_wrapper_factory_usage_without_name(monkeypatch):
    """Test calling python_wrapper as a factory without a name argument."""
    
    # Usage: @python_wrapper -> wrapper_factory
    wrapper_factory = python_wrapper()
    
    def my_func(a):
        return a * 2

    wrapped_func = wrapper_factory(my_func)
    
    # Execute the wrapped function
    result = wrapped_func(5)

    # Assertions
    assert result == 10
    
    # Check if tracing was initialized
    mock_trace_instance.prepare.assert_called_once()
    
    # Check if the core execution wrapper was called with name=None (default)
    mock_wrap_python_function.assert_called_once_with(
        my_func, (5,), {}, name=None
    )

def test_python_wrapper_preserves_metadata(monkeypatch):
    """Test that the resulting wrapper function preserves metadata (functools.wraps)."""
    
    @python_wrapper
    def original_func(x):
        return x
    
    # Check the name attribute
    assert original_func.__name__ == 'original_func'
    # Check the docstring attribute
    assert original_func.__doc__ == "Original function doc."

    # Re-test with docstring
    @python_wrapper
    def func_with_doc(x):
        return x
    func_with_doc.__doc__ = "Original function doc."
    
    assert func_with_doc.__doc__ == "Original function doc."
