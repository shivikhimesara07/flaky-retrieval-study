import pytest
import mock
import functools
from unittest.mock import MagicMock

# Mock necessary modules and functions from the epsagon project structure
# We need to mock the entire epsagon namespace where the function interacts with it.
class MockTrace:
    def prepare(self):
        pass
    def send_traces(self):
        pass
    def set_runner(self):
        pass

class MockTraceFactory:
    def get_or_create_trace(self):
        return MockTrace()

# Patch the dependencies before importing/using the function under test
mock_trace_factory = MockTraceFactory()
mock_trace_module = mock.MagicMock()
mock_trace_module.trace_factory = mock_trace_factory

# Mock the external function used inside the wrapper logic
mock_wrap_python_function = mock.MagicMock(return_value="wrapped_result")


# Since the implementation of `python_wrapper` relies on internal imports
# (like `epsagon.trace.trace_factory` and `wrap_python_function`),
# we need to use mock.patch to ensure our tests run correctly against the source code.

# We simulate the environment where the function resides, replacing its dependencies.
@mock.patch('epsagon.trace.trace_factory', new=mock_trace_module)
@mock.patch('epsagon.wrappers.python_function.wrap_python_function', new=mock_wrap_python_function)
def test_python_wrapper_decorator_basic_usage():
    """Tests usage when called as @python_wrapper."""
    
    # The function under test is imported here after patching dependencies
    from epsagon.wrappers.python_function import python_wrapper

    @python_wrapper
    def my_function(a, b):
        return "original"

    # Execute the decorated function
    result = my_function(1, 2)

    # Assertions
    assert result == "wrapped_result"
    
    # Check trace preparation
    mock_trace_module.trace_factory.get_or_create_trace.assert_called_once()
    
    # Check wrapper function call
    mock_wrap_python_function.assert_called_once_with(
        my_function, (1, 2), {}, name=None
    )


@mock.patch('epsagon.trace.trace_factory', new=mock_trace_module)
@mock.patch('epsagon.wrappers.python_function.wrap_python_function', new=mock_wrap_python_function)
def test_python_wrapper_decorator_with_name_kwarg():
    """Tests usage when called as @python_wrapper(name='my-resource')."""
    
    from epsagon.wrappers.python_function import python_wrapper

    MY_NAME = "test-resource"

    @python_wrapper(name=MY_NAME)
    def my_function(a):
        return "original"

    # Execute the decorated function
    result = my_function(1)

    # Assertions
    assert result == "wrapped_result"
    
    # Check trace preparation
    mock_trace_module.trace_factory.get_or_create_trace.assert_called_once()
    
    # Check wrapper function call, ensuring the name is passed correctly
    mock_wrap_python_function.assert_called_once_with(
        my_function, (1,), {}, name=MY_NAME
    )


@mock.patch('epsagon.trace.trace_factory', new=mock_trace_module)
@mock.patch('epsagon.wrappers.python_function.wrap_python_function', new=mock_wrap_python_function)
def test_python_wrapper_direct_call_with_function():
    """Tests usage when called directly: python_wrapper(my_function)."""
    
    from epsagon.wrappers.python_function import python_wrapper

    def my_function(a):
        return "original"

    # Apply the wrapper manually
    wrapped_func = python_wrapper(my_function)

    # Execute the wrapped function
    result = wrapped_func(1)

    # Assertions
    assert result == "wrapped_result"
    
    # Check trace preparation
    mock_trace_module.trace_factory.get_or_create_trace.assert_called_once()
    
    # Check wrapper function call
    mock_wrap_python_function.assert_called_once_with(
        my_function, (1,), {}, name=None
    )


@mock.patch('epsagon.trace.trace_factory', new=mock_trace_module)
@mock.patch('epsagon.wrappers.python_function.wrap_python_function', new=mock_wrap_python_function)
def test_python_wrapper_direct_call_with_name_kwarg():
    """Tests usage when called directly: python_wrapper(my_function, name='...') (Less common but possible)."""
    
    from epsagon.wrappers.python_function import python_wrapper

    MY_NAME = "direct-resource"

    def my_function(a):
        return "original"

    # Apply the wrapper manually, passing kwargs
    wrapped_func = python_wrapper(my_function, name=MY_NAME)

    # Execute the wrapped function
    result = wrapped_func(1)

    # Assertions
    assert result == "wrapped_result"
    
    # Check trace preparation
    mock_trace_module.trace_factory.get_or_create_trace.assert_called_once()
    
    # Check wrapper function call, ensuring the name is passed correctly
    mock_wrap_python_function.assert_called_once_with(
        my_function, (1,), {}, name=MY_NAME
    )
