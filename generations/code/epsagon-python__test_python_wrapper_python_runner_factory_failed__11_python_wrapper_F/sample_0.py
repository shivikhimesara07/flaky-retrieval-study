import sys
import mock
import pytest
from collections import namedtuple

# Add the parent directory to the path to allow importing epsagon modules
# This is necessary if running tests outside the project root structure
sys.path.insert(0, '.')

from epsagon.wrappers.python_function import python_wrapper
from epsagon import trace_factory


# --- Mocking Setup ---

# Mock for the trace object
trace_mock = mock.MagicMock()

# Mock for the external function that does the actual execution
mock_wrap_python_function = mock.MagicMock(return_value='mock_result')


@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    side_effect=lambda: trace_mock
)
def test_python_wrapper_basic_execution(mock_trace_factory_side_effect):
    """Test successful execution of the wrapped function."""
    
    # Patch the dependency that does the actual work
    with mock.patch('epsagon.wrappers.python_function.wrap_python_function', 
                    side_effect=mock_wrap_python_function) as mock_runner:

        @python_wrapper
        def my_function(a, b):
            return a + b

        # Execution
        result = my_function(1, 2)

        # Assertions
        assert result == 'mock_result'
        trace_mock.prepare.assert_called_once()
        mock_runner.assert_called_once_with(
            my_function, (1, 2), {}, name=None
        )


@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    side_effect=lambda: trace_mock
)
def test_python_wrapper_with_custom_name(mock_trace_factory_side_effect):
    """Test that the custom 'name' keyword argument is correctly captured and passed."""
    
    # Patch the dependency that does the actual work
    with mock.patch('epsagon.wrappers.python_function.wrap_python_function', 
                    side_effect=mock_wrap_python_function) as mock_runner:
        
        @python_wrapper(name='my-custom-resource')
        def my_function(a):
            return a

        # Execution
        my_function(5)

        # Assertions
        trace_mock.prepare.assert_called_once()
        # Check that the name argument is passed to the underlying runner
        mock_runner.assert_called_once()
        args, kwargs = mock_runner.call_args[0]
        assert kwargs['name'] == 'my-custom-resource'


@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    side_effect=lambda: trace_mock
)
def test_python_wrapper_with_kwargs_and_args(mock_trace_factory_side_effect):
    """Test that arguments are passed correctly, including complex kwargs."""
    
    test_params = {'x': 10, 'y': 20}
    test_args = (1, 2)

    # Patch the dependency that does the actual work
    with mock.patch('epsagon.wrappers.python_function.wrap_python_function', 
                    side_effect=mock_wrap_python_function) as mock_runner:

        @python_wrapper
        def my_function(a, b, **kwargs):
            pass

        # Execution
        my_function(*test_args, **test_params)

        # Assertions
        trace_mock.prepare.assert_called_once()
        # Check that the arguments are passed correctly
        mock_runner.assert_called_once()
        args, kwargs = mock_runner.call_args[0]
        assert args == test_args
        assert kwargs == test_params


@mock.patch(
    'epsagon.trace.trace_factory.get_or_create_trace',
    side_effect=lambda: trace_mock
)
def test_python_wrapper_raises_when_runner_fails(mock_trace_factory_side_effect):
    """Test that the wrapper propagates exceptions if the underlying runner fails."""
    
    expected_exception = ValueError("Runner failed")
    
    # Patch the dependency that does the actual work to raise an error
    with mock.patch('epsagon.wrappers.python_function.wrap_python_function', 
                    side_effect=expected_exception) as mock_runner:
        
        @python_wrapper
        def my_function():
            pass

        # Assert that the exception is raised when calling the wrapper
        with pytest.raises(ValueError) as excinfo:
            my_function()

        assert "Runner failed" in str(excinfo.value)
        trace_mock.prepare.assert_called_once()


def test_python_wrapper_direct_function_passing(mocker):
    """
    Test the less common use case: passing the function directly
    (e.g., wrapper(my_func)).
    """
    
    # Mock the internal wrapper structure
    mock_inner_wrapper = mocker.MagicMock()
    
    # Simulate the initial check: len(args) == 1 and callable(args[0])
    # This mimics the logic: if len(args) == 1 and callable(args[0]): return _inner_wrapper(args[0])
    
    # We manually call the logic path that checks for direct passing
    
    # 1. Define a dummy function
    def dummy_func():
        pass
        
    # 2. Manually execute the initial check logic path
    result_wrapper = python_wrapper(dummy_func)
    
    # 3. Assert that the result is the inner wrapper function
    assert result_wrapper == mock_inner_wrapper
    
    # If we were to call result_wrapper, we would verify the subsequent behavior.
    # For this unit test, we verify the signature/return type of the initial call path.
