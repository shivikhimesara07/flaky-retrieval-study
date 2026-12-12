import sys
import mock
import pytest
from unittest import mock
from functools import wraps
from collections import namedtuple

# Since the function is being tested, we need to import it.
# We must assume the local project structure allows this import.
from epsagon.wrappers.python_function import python_wrapper

# Mocking external dependencies
# 1. epsagon.trace.trace_factory
trace_mock = mock.MagicMock()
trace_factory_mock = mock.MagicMock()

# 2. wrap_python_function (the function that performs the actual tracing logic)
wrap_py_func_mock = mock.MagicMock()

# Setup patching environment
@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    return_value=trace_mock
)
@mock.patch(
    'epsagon.wrappers.python_function.wrap_python_function',
    return_value='wrapped_result'
)
def test_python_wrapper_decorator_basic(mock_wrap_python_function, mock_get_or_create_trace):
    """Tests basic usage of the decorator without arguments."""
    
    @python_wrapper
    def original_func(a, b):
        return a + b

    # Call the decorated function
    result = original_func(1, 2)

    # Assertions
    assert result == 'wrapped_result'
    
    # Check that tracing preparation occurred
    trace_mock.prepare.assert_called_once()
    
    # Check that the inner wrapper called the dependency logic
    # Note: args and kwargs passed to the original function are passed to wrap_python_function
    mock_wrap_python_function.assert_called_once_with(
        original_func, (1, 2), {}, name=None
    )


@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    return_value=trace_mock
)
@mock.patch(
    'epsagon.wrappers.python_function.wrap_python_function',
    return_value='wrapped_result_named'
)
def test_python_wrapper_decorator_with_name(mock_wrap_python_function, mock_get_or_create_trace):
    """Tests usage of the decorator with a specific 'name' argument."""
    
    RESOURCE_NAME = 'my-custom-resource'
    
    @python_wrapper(name=RESOURCE_NAME)
    def original_func():
        pass

    # Call the decorated function
    result = original_func()

    # Assertions
    assert result == 'wrapped_result_named'
    
    # Check that the inner wrapper called the dependency logic, passing the name
    mock_wrap_python_function.assert_called_once_with(
        original_func, (), {}, name=RESOURCE_NAME
    )


@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    return_value=trace_mock
)
@mock.patch(
    'epsagon.wrappers.python_function.wrap_python_function',
    return_value='wrapped_result_factory'
)
def test_python_wrapper_factory_usage(mock_wrap_python_function, mock_get_or_create_trace):
    """Tests usage of python_wrapper as a factory function (passing func as arg)."""
    
    def original_func(x):
        return x * 2

    # Use as a factory:
    wrapped_func = python_wrapper(original_func)
    
    # Call the wrapped function
    result = wrapped_func(5)

    # Assertions
    assert result == 'wrapped_result_factory'
    
    # Check that the inner wrapper called the dependency logic
    mock_wrap_python_function.assert_called_once_with(
        original_func, (5,), {}, name=None
    )


@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    return_value=trace_mock
)
@mock.patch(
    'epsagon.wrappers.python_function.wrap_python_function',
    return_value='wrapped_result_factory_named'
)
def test_python_wrapper_factory_usage_with_name(mock_wrap_python_function, mock_get_or_create_trace):
    """Tests usage of python_wrapper as a factory with a specific 'name' argument."""
    
    RESOURCE_NAME = 'factory-name'
    def original_func(y):
        return y

    # Use as a factory with name:
    wrapped_func = python_wrapper(original_func, name=RESOURCE_NAME)
    
    # Call the wrapped function
    result = wrapped_func(10)

    # Assertions
    assert result == 'wrapped_result_factory_named'
    
    # Check that the inner wrapper called the dependency logic, passing the name
    mock_wrap_python_function.assert_called_once_with(
        original_func, (10,), {}, name=RESOURCE_NAME
    )


@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    return_value=trace_mock
)
@mock.patch(
    'epsagon.wrappers.python_function.wrap_python_function',
    return_value='wrapped_result_metadata'
)
def test_python_wrapper_preserves_function_metadata(mock_wrap_python_function, mock_get_or_create_trace):
    """Ensures that the wrapper correctly uses functools.wraps and preserves function metadata."""

    @python_wrapper(name='metadata-test')
    def original_func(a):
        """This is a docstring."""
        return a
    
    # Check that the wrapper function is callable
    assert callable(original_func)
    
    # Check metadata preservation
    assert original_func.__name__ == 'original_func'
    assert original_func.__doc__ == 'This is a docstring.'

    # Execute to ensure internal mocking works
    original_func(1)
    
    # Check the argument passed to wrap_python_function (including the original function object)
    mock_wrap_python_function.assert_called_once()
    
    # The first argument passed to wrap_python_function should be the original function
    args, kwargs = mock_wrap_python_function.call_args[0]
    assert args[0] == original_func
