import mock
import pytest
import functools
from unittest.mock import MagicMock

# Import the function under test
from epsagon.wrappers.python_function import python_wrapper

# Mock dependencies
trace_mock = MagicMock()
wrap_function_mock = MagicMock()

@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    side_effect=lambda: trace_mock
)
@mock.patch(
    'epsagon.wrappers.python_function.wrap_python_function',
    side_effect=wrap_function_mock
)
def test_python_wrapper_basic_decorator(mock_wrap_python_function, mock_get_trace):
    """
    Tests basic decorator usage (@python_wrapper) where no name is provided.
    """
    @python_wrapper
    def test_function():
        return "test_result"

    # Execute the decorated function
    result = test_function()

    # Assertions
    trace_mock.prepare.assert_called_once()
    # Check that wrap_python_function was called with the correct signature and default name
    mock_wrap_python_function.assert_called_once_with(
        test_function, (), {}, name=None
    )
    # Ensure the wrapper passes back the result of the inner function
    assert result == "test_result"


@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    side_effect=lambda: trace_mock
)
@mock.patch(
    'epsagon.wrappers.python_function.wrap_python_function',
    side_effect=wrap_function_mock
)
def test_python_wrapper_with_name_decorator(mock_wrap_python_function, mock_get_trace):
    """
    Tests decorator usage with a specific name keyword argument.
    """
    resource_name = "my-custom-resource"

    @python_wrapper(name=resource_name)
    def test_function(a, b):
        return a + b

    # Execute the decorated function
    result = test_function(1, 2)

    # Assertions
    trace_mock.prepare.assert_called_once()
    # Check that wrap_python_function was called with the correct name
    mock_wrap_python_function.assert_called_once_with(
        test_function, (1, 2), {}, name=resource_name
    )
    assert result == 3


@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    side_effect=lambda: trace_mock
)
@mock.patch(
    'epsagon.wrappers.python_function.wrap_python_function',
    side_effect=wrap_function_mock
)
def test_python_wrapper_manual_decorator_application(mock_wrap_python_function, mock_get_trace):
    """
    Tests manual application of the wrapper (python_wrapper(func)).
    """
    def test_function_manual(x):
        return x * 2

    # Manually apply the decorator
    wrapped_function = python_wrapper(test_function_manual)

    # Execute the wrapped function
    result = wrapped_function(5)

    # Assertions
    trace_mock.prepare.assert_called_once()
    # Check that wrap_python_function was called correctly
    mock_wrap_python_function.assert_called_once_with(
        test_function_manual, (5,), {}, name=None
    )
    assert result == 10


@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    side_effect=lambda: trace_mock
)
@mock.patch(
    'epsagon.wrappers.python_function.wrap_python_function',
    side_effect=wrap_function_mock
)
def test_python_wrapper_handles_kwargs_and_args(mock_wrap_python_function, mock_get_trace):
    """
    Tests that both positional and keyword arguments are correctly passed through.
    """
    resource_name = "complex-call"

    @python_wrapper(name=resource_name)
    def test_function_complex(a, b=2, c="default"):
        return a + b + 1

    # Call with mixed arguments
    result = test_function_complex(10, c="custom")

    # Assertions
    trace_mock.prepare.assert_called_once()
    # Check that wrap_python_function received the correct arguments (positional and keyword)
    mock_wrap_python_function.assert_called_once_with(
        test_function_complex, (10,), {'b': 2, 'c': 'custom'}, name=resource_name
    )
    assert result == 13
