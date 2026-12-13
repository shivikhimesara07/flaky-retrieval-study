import pytest
from unittest import mock
import functools

# We must mock the entire epsagon module structure since we are testing the wrapper logic
# in isolation without a full Epsagon environment.
@pytest.fixture(autouse=True)
def mock_epsagon_dependencies():
    with mock.patch('epsagon.wrappers.python_function.wrap_python_function', autospec=True) as mock_wrap_func:
        with mock.patch('epsagon.wrappers.python_function.epsagon') as mock_epsagon:
            # Setup the trace structure: trace_factory -> get_or_create_trace -> return a mock trace object
            mock_trace = mock.Mock()
            mock_epsagon.trace.trace_factory.get_or_create_trace.return_value = mock_trace
            yield mock_wrap_func, mock_epsagon, mock_trace

# Import the function under test using the specified path
from epsagon.wrappers.python_function import python_wrapper


def test_python_wrapper_no_args(mock_wrap_func, mock_epsagon, mock_trace):
    """Test usage where @python_wrapper() or @python_wrapper is used."""
    def dummy_func(a, b):
        return a + b

    # Apply the decorator
    wrapped_func = python_wrapper(dummy_func)

    # Execute the wrapped function
    result = wrapped_func(1, 2)

    # Assertions on execution flow
    assert result == mock_wrap_func.call_args[0][0] # check if the result is what wrap_python_function returns
    mock_epsagon.trace.trace_factory.get_or_create_trace.assert_called_once()
    mock_trace.prepare.assert_called_once()
    
    # Assert that wrap_python_function was called with the correct arguments
    # Note: The wrapper doesn't explicitly set a name here, so we rely on the internal logic
    # that passes 'name=None' or relies on the default provided by the wrapper structure.
    mock_wrap_func.assert_called_once()
    args, kwargs = mock_wrap_func.call_args[0]
    assert args[0] == dummy_func
    assert kwargs['args'] == (1, 2)
    assert kwargs['kwargs'] == {}
    # The name should be None if not explicitly set via kwargs
    assert kwargs['name'] is None


def test_python_wrapper_with_name(mock_wrap_func, mock_epsagon, mock_trace):
    """Test usage where @python_wrapper(name='my-resource') is used."""
    def dummy_func(a):
        return a * 2

    # Apply the decorator with a specific name
    wrapped_func = python_wrapper(name='test-resource')(dummy_func)

    # Execute the wrapped function
    result = wrapped_func(5)

    # Assertions on execution flow
    mock_epsagon.trace.trace_factory.get_or_create_trace.assert_called_once()
    mock_trace.prepare.assert_called_once()

    # Check that wrap_python_function was called with the specific name
    mock_wrap_func.assert_called_once()
    args, kwargs = mock_wrap_func.call_args[0]
    assert args[0] == dummy_func
    assert kwargs['name'] == 'test-resource'
    assert kwargs['args'] == (5,)
    assert kwargs['kwargs'] == {}


def test_python_wrapper_handles_kwargs(mock_wrap_func, mock_epsagon, mock_trace):
    """Test that keyword arguments are correctly passed through the wrapper."""
    def dummy_func(a, b=10):
        return a + b

    # Apply the decorator
    wrapped_func = python_wrapper(dummy_func)

    # Execute the wrapped function, passing keyword arguments
    result = wrapped_func(1, b=20)

    # Check that wrap_python_function received the original keyword arguments
    mock_wrap_func.assert_called_once()
    args, kwargs = mock_wrap_func.call_args[0]

    # The args captured by the wrapper should be (1,)
    assert args[0] == dummy_func
    assert kwargs['args'] == (1,)
    # The kwargs captured by the wrapper should be {'b': 20}
    assert kwargs['kwargs'] == {'b': 20}


def test_python_wrapper_handles_complex_call(mock_wrap_func, mock_epsagon, mock_trace):
    """Test complex scenario: function called with multiple positional and keyword arguments."""
    def complex_func(x, y, z):
        return x + y + z

    wrapped_func = python_wrapper(complex_func)
    
    # Call with positional and keyword arguments
    wrapped_func(1, 2, z=3)

    mock_wrap_func.assert_called_once()
    args, kwargs = mock_wrap_func.call_args[0]
    
    # Positional arguments should be (1, 2)
    assert kwargs['args'] == (1, 2)
    # Keyword arguments should be {'z': 3}
    assert kwargs['kwargs'] == {'z': 3}
