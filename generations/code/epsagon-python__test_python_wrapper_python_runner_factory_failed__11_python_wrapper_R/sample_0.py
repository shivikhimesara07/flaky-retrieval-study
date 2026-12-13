import functools
import mock
import pytest
import sys
import epsagon.trace
import epsagon.wrappers.python_function

# Set up the path for the module under test if running in isolation
# In a real test suite, this would be handled by pytest discovery.
# For this exercise, we assume epsagon is accessible.

# --- Mocks setup ---

# We need a mock for the TraceFactory and the internal wrap_python_function
MockTraceFactory = mock.MagicMock()
MockTrace = mock.MagicMock()

# Patch the dependencies before running tests
@pytest.fixture(autouse=True)
def mock_dependencies():
    with mock.patch('epsagon.trace.trace_factory', MockTraceFactory), \
         mock.patch('epsagon.wrappers.python_function.wrap_python_function') as mock_wrap:
        yield mock_wrap

def test_wrapper_with_name_kwarg(mock_wrap):
    """Tests the wrapper when 'name' is provided via keyword arguments."""
    
    test_name = 'test-resource-name'
    
    @epsagon.wrappers.python_function.python_wrapper(name=test_name)
    def decorated_function(a, b):
        return 42

    # Execute the decorated function
    result = decorated_function(1, 2)

    # Assert execution result
    assert result == 42

    # Assert that the inner function (wrap_python_function) was called correctly
    # Note: We check the *original* signature of the function (decorated_function)
    # to ensure the arguments passed are correct.
    mock_wrap.assert_called_once()
    
    # Check the arguments passed to wrap_python_function
    # Arguments should be: func, args, kwargs, name
    func_arg = mock_wrap.call_args[0][0]
    args_arg = mock_wrap.call_args[0][1]
    kwargs_arg = mock_wrap.call_args[0][2]
    name_arg = mock_wrap.call_args[0][3]

    assert func_arg.__name__ == 'decorated_function'
    assert args_arg == (1, 2)
    assert kwargs_arg == {}
    assert name_arg == test_name

def test_wrapper_default_name(mock_wrap):
    """Tests the wrapper when 'name' is not provided (it should default to function name)."""
    
    @epsagon.wrappers.python_function.python_wrapper()
    def decorated_function(x):
        return x * 2

    # Execute the decorated function
    result = decorated_function(5)

    # Assert execution result
    assert result == 10

    # Assert that the inner function (wrap_python_function) was called correctly
    mock_wrap.assert_called_once()
    
    # Check the arguments passed to wrap_python_function
    name_arg = mock_wrap.call_args[0][3]
    
    # Since no 'name' was passed via kwargs, the default behavior of the wrapper
    # should use the function name.
    assert name_arg == 'decorated_function'

def test_wrapper_callable_input_positional(mock_wrap):
    """Tests the case where the function is passed as the sole positional argument."""
    
    def raw_function(c):
        return c + 1

    # Call the wrapper factory with the function object
    wrapped_func = epsagon.wrappers.python_function.python_wrapper(raw_function)

    # Execute the wrapped function
    result = wrapped_func(3)

    # Assert execution result
    assert result == 4

    # Assert that the inner function (wrap_python_function) was called correctly
    mock_wrap.assert_called_once()
    
    # Check the arguments passed to wrap_python_function
    name_arg = mock_wrap.call_args[0][3]
    
    # The name should default to the function's __name__
    assert name_arg == 'raw_function'

def test_wrapper_handles_args_and_kwargs(mock_wrap):
    """Tests that all positional and keyword arguments are correctly passed to the inner execution."""
    
    def target_function(p1, p2, *pargs, **kargs):
        return p1 + p2

    # Use the decorator style
    @epsagon.wrappers.python_function.python_wrapper()
    def decorated_function(a, b):
        # This function body doesn't matter, we are testing the wrapper's behavior
        pass

    # Execute the decorated function with complex arguments
    args_to_pass = (10, 20, 'extra', 3.14)
    kwargs_to_pass = {'k1': 1, 'k2': 2}

    # Manually mock the return value of wrap_python_function to test argument passing
    mock_wrap.side_effect = [100] 

    result = decorated_function(*args_to_pass, **kwargs_to_pass)

    # Assert execution result (from the mock setup)
    assert result == 100

    # Assert that the inner function (wrap_python_function) was called correctly
    mock_wrap.assert_called_once()
    
    # Check the arguments passed to wrap_python_function
    args_arg = mock_wrap.call_args[0][1]
    kwargs_arg = mock_wrap.call_args[0][2]
    
    # The wrapper should pass the original args/kwargs through
    # Note: Due to Python's internal mechanics, we check the tuple/dict structure
    # that was passed *to* the decorated function, not the one passed to the target_function definition.
    
    # Since the wrapper uses the arguments it received when it was called (args_to_pass, kwargs_to_pass),
    # we check if those were forwarded.
    assert args_arg == (10, 20, 'extra', 3.14)
    assert kwargs_arg == {'k1': 1, 'k2': 2}

def test_wrapper_raises_error_if_args_are_not_callable(mock_wrap):
    """Tests that the wrapper fails if it is called with non-callable arguments."""
    
    # The structure of the implementation uses `if len(args) == 1 and callable(args[0]):`
    # If we pass [1], it should fail the check and return _inner_wrapper (which is wrong).
    # However, the code relies on the assumption that if it's not a single callable, it must be a decorator.
    # Let's test the intended failure mode: calling the wrapper factory with too many arguments.
    
    # If we call it with two arguments (1, 2), it should return _inner_wrapper, which expects a function.
    
    wrapped_wrapper = epsagon.wrappers.python_function.python_wrapper(1, 2)
    
    # wrapped_wrapper is the internal function factory, not the final decorator.
    # Calling it should result in an attempt to call the wrapper with non-callable arguments.
    with pytest.raises(TypeError):
        # This tests the state where the wrapper is called expecting a function
        wrapped_wrapper(None)
