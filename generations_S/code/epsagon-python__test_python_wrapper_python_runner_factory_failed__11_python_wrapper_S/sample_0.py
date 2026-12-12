import pytest
import mock
import functools
from unittest import mock
from epsagon.wrappers.python_function import python_wrapper
from epsagon import trace_factory

# Helper function to create a dummy trace object for mocking
def create_mock_trace():
    mock_trace = mock.MagicMock()
    # Ensure .prepare() can be called
    mock_trace.prepare = mock.Mock()
    return mock_trace

@pytest.fixture
def mock_trace_factory():
    """Fixture to patch the trace factory globally for tests."""
    with mock.patch('epsagon.trace.trace_factory') as mock_factory:
        yield mock_factory

@pytest.fixture
def mock_wrap_python_function():
    """Fixture to patch the function that performs the core wrapping logic."""
    # We mock the specific implementation used by python_wrapper
    with mock.patch('epsagon.wrappers.python_function.wrap_python_function') as mock_wrap:
        yield mock_wrap

def test_python_wrapper_with_name_decorator(mock_trace_factory, mock_wrap_python_function):
    """Test the standard decorator usage specifying a resource name."""
    test_name = 'my-named-resource'
    
    # Mock the return value of the core wrapping function
    expected_result = {'status': 'ok', 'data': 123}
    mock_wrap_python_function.return_value = expected_result

    @python_wrapper(name=test_name)
    def decorated_function(a, b=1):
        return a + b

    # Execute the wrapped function
    result = decorated_function(5, b=10)

    # Assertions on the result
    assert result == expected_result
    assert result['status'] == 'ok'

    # Assertions on the internal mechanism
    # 1. Trace initialization check
    mock_trace_factory.get_or_create_trace.assert_called()
    
    # 2. Core function wrapping check
    # The wrapper should be called with the correct arguments (the function itself, args, kwargs, name)
    args, kwargs = [5, 10]
    mock_wrap_python_function.assert_called_once()
    
    # Check the arguments passed to wrap_python_function
    call_args, call_kwargs = mock_wrap_python_function.call_args[0]
    assert call_args[0] == decorated_function.__wrapped__
    assert call_args[1] == args
    assert call_args[2] == kwargs
    assert call_kwargs['name'] == test_name


def test_python_wrapper_default_name(mock_trace_factory, mock_wrap_python_function):
    """Test the case where no name is provided, defaulting to the function name."""
    
    # Mock the return value of the core wrapping function
    expected_result = 'default success'
    mock_wrap_python_function.return_value = expected_result

    @python_wrapper
    def decorated_function(x):
        return x * 2

    # Execute the wrapped function
    result = decorated_function(3)

    # Assertions on the result
    assert result == expected_result

    # Assertions on the internal mechanism
    mock_trace_factory.get_or_create_trace.assert_called()
    
    # Check the arguments passed to wrap_python_function
    # When no 'name' is provided via kwargs, the 'name' argument in the internal logic 
    # (which comes from `name = kwargs.get('name')`) should be None.
    call_args, call_kwargs = mock_wrap_python_function.call_args[0]
    assert call_kwargs['name'] is None


def test_python_wrapper_direct_function_call(mock_wrap_python_function):
    """Test the unusual path where the wrapper is called with the function object directly."""
    
    # Setup the function object
    def target_function(a, b):
        return a + b
    
    # Mock the return value of the core wrapping function
    expected_result = 100
    mock_wrap_python_function.return_value = expected_result

    # Simulate the wrapper being called as a factory: wrapper(target_function)
    # The wrapper returns the inner function (_inner_wrapper)
    wrapped_func = python_wrapper(target_function)

    # Execute the returned wrapper
    result = wrapped_func(10, 20)

    # Assertions
    assert result == expected_result
    
    # Check arguments passed to wrap_python_function
    # In this path, args=[target_function], kwargs={}
    call_args, call_kwargs = mock_wrap_python_function.call_args[0]
    assert call_args[0] == target_function
    assert call_args[1] == [10, 20] # args passed to the inner wrapper
    assert call_args[2] == {}
    assert call_kwargs['name'] is None


def test_python_wrapper_handling_of_arguments_and_types(mock_wrap_python_function):
    """Test that all arguments (positional and keyword) are correctly passed."""
    
    # Define a dummy function to be wrapped
    def target_func():
        pass
    
    # Set up the wrapped function (using the factory pattern for easy argument control)
    wrapped_func = python_wrapper(target_func)

    # Call the wrapper with complex arguments
    test_args = (1, 'test')
    test_kwargs = {'key': [42], 'flag': True}
    
    result = wrapped_func(*test_args, **test_kwargs)

    # Check that the underlying core function received the correct inputs
    call_args, call_kwargs = mock_wrap_python_function.call_args[0]
    
    # The actual args/kwargs passed to the inner wrapper are stored in call_args[1] and call_args[2]
    assert call_args[1] == test_args
    assert call_args[2] == test_kwargs


def test_python_wrapper_behavior_when_no_arguments_are_provided(mock_wrap_python_function):
    """Test the case where the decorator is used with no arguments (e.g., @python_wrapper())."""
    
    expected_result = 'empty call'
    mock_wrap_python_function.return_value = expected_result

    @python_wrapper()
    def decorated_function():
        pass

    # Execute the wrapped function
    result = decorated_function()

    # Assertions
    assert result == expected_result
    
    # Check arguments passed to wrap_python_function
    call_args, call_kwargs = mock_wrap_python_function.call_args[0]
    assert call_args[1] == []  # args should be empty list
    assert call_args[2] == {}  # kwargs should be empty dict
    assert call_kwargs['name'] is None


def test_python_wrapper_is_a_decorator_and_returns_a_callable(mock_wrap_python_function):
    """Ensure the wrapper correctly returns a callable function."""
    
    @python_wrapper()
    def some_func():
        pass
    
    assert callable(some_func)
    
    # Check that the function signature was preserved (basic check)
    assert some_func.__name__ == 'some_func'
    assert functools.wraps(some_func).__name__ == 'some_func'
