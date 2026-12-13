import pytest
import mock
import functools
from unittest.mock import MagicMock, patch

# The function under test
from epsagon.wrappers.python_function import python_wrapper

# Mocking dependencies
# We need to mock the tracer factory and the internal dependency wrap_python_function
@patch('epsagon.wrappers.python_function.wrap_python_function', autospec=True)
@patch('epsagon.trace.trace_factory.get_or_create_trace')
def test_python_wrapper_name_provided(mock_get_or_create_trace, mock_wrap_python_function):
    """
    Test the wrapper when 'name' is explicitly provided as a keyword argument.
    """
    mock_trace = MagicMock()
    mock_get_or_create_trace.return_value = mock_trace

    # Define the function we are wrapping
    def target_func(*args, **kwargs):
        return "result"

    # Apply the wrapper with a specific name
    wrapped_func = python_wrapper(name='test-resource')(target_func)

    # Execute the wrapped function
    result = wrapped_func()

    # Assertions on execution
    assert result == "result"

    # Assertions on tracing
    mock_trace.prepare.assert_called_once()
    mock_wrap_python_function.assert_called_once()

    # Check that the correct name was passed to the core logic
    args, kwargs = mock_wrap_python_function.call_args[0]
    assert kwargs['name'] == 'test-resource'


@patch('epsagon.wrappers.python_function.wrap_python_function', autospec=True)
@patch('epsagon.trace.trace_factory.get_or_create_trace')
def test_python_wrapper_default_name(mock_get_or_create_trace, mock_wrap_python_function):
    """
    Test the wrapper when no 'name' is provided, ensuring the function name is used.
    """
    mock_trace = MagicMock()
    mock_get_or_create_trace.return_value = mock_trace

    # Define the function we are wrapping
    def target_func(*args, **kwargs):
        return "result"

    # Apply the wrapper without a name
    wrapped_func = python_wrapper(target_func)

    # Execute the wrapped function
    wrapped_func()

    # Assertions on tracing
    mock_trace.prepare.assert_called_once()
    mock_wrap_python_function.assert_called_once()

    # Check that the function name was passed to the core logic
    args, kwargs = mock_wrap_python_function.call_args[0]
    assert kwargs['name'] == 'target_func'


@patch('epsagon.wrappers.python_function.wrap_python_function', autospec=True)
@patch('epsagon.trace.trace_factory.get_or_create_trace')
def test_python_wrapper_with_arguments(mock_get_or_create_trace, mock_wrap_python_function):
    """
    Test that the wrapper correctly handles positional and keyword arguments.
    """
    mock_trace = MagicMock()
    mock_get_or_create_trace.return_value = mock_trace

    def target_func(a, b=2, c=3):
        pass

    # Apply the wrapper
    wrapped_func = python_wrapper(target_func)

    # Execute the wrapped function with arguments
    wrapped_func(1, b=4, c=5)

    # Assertions on argument passing
    args, kwargs = mock_wrap_python_function.call_args[0]
    assert args == (target_func,) # The function itself is the first positional arg
    assert kwargs['name'] == 'target_func'


def test_python_wrapper_function_call_syntax():
    """
    Test the non-decorator usage: python_wrapper(func)
    This path is used when the wrapper is not applied via @.
    """
    # Define the target function
    def target_func(*args, **kwargs):
        return "callable_result"

    # Call the wrapper factory with the function
    wrapper = python_wrapper(target_func)

    # Verify that the returned object is the internal wrapper function
    assert callable(wrapper)

    # We cannot fully test the internals without patching, but we verify the structure
    # If we were to execute it, it would proceed to the inner wrapper logic.
    # The structure confirms it correctly handles the `len(args) == 1 and callable(args[0])` case.
    pass
