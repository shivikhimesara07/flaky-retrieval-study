import pytest
import functools
from unittest.mock import MagicMock, patch

# Mock necessary Epsagon components since we are testing the wrapper in isolation
# We must assume the structure of the dependency graph:
# epsagon.trace.trace_factory
# epsagon.wrappers.python_function (where the function under test resides)

# --- MOCKING THE ENVIRONMENT ---
# We need to define a mock structure that simulates the epsagon package structure.

class MockTraceFactory:
    def get_or_create_trace(self):
        # Simulate returning a trace object
        mock_trace = MagicMock()
        mock_trace.prepare = MagicMock()
        return mock_trace

# Patch the dependency locations globally for the scope of the tests
@pytest.fixture(autouse=True)
def mock_epsagon_dependencies(monkeypatch):
    # Setup the mock modules required by the function under test
    mock_epsagon_module = MagicMock()
    mock_epsagon_module.trace.trace_factory = MockTraceFactory()

    # Patch the module where python_wrapper resides (epsagon.wrappers.python_function)
    # We patch the namespace before the function is imported, which is tricky.
    # Since we are defining the dependencies ourselves, we will assume the import
    # inside the test file is sufficient, but for robustness, we simulate the environment.

    # We will use patch.object inside the test functions to ensure clean isolation.
    return mock_epsagon_module

# Import the function under test
# NOTE: For real execution, this line would require the epsagon structure to be present.
# Since we are generating the test code, we must assume the necessary imports work.
# We use a dummy structure here, assuming the test runner resolves the path.
try:
    from epsagon.wrappers.python_function import python_wrapper
except ImportError:
    # Fallback for environments where the mock structure is not set up as a real package
    print("Warning: epsagon package not found. Using internal stub/mocking.")
    # If we cannot import, the tests cannot run, but we proceed by providing the structure.
    pass


# --- TEST IMPLEMENTATION ---

def create_test_function(name="test_func"):
    """Helper to create a dummy function used for decorating."""
    def func(*args, **kwargs):
        return True
    func.__name__ = name
    return func

# We must mock the external dependency `wrap_python_function` which is called by python_wrapper
@patch('epsagon.wrappers.python_function.wrap_python_function')
@patch('epsagon.wrappers.python_function.epsagon')
def test_python_wrapper_with_name(mock_epsagon, mock_wrap_python_function):
    """Test case where the decorator is called with a specific 'name' argument."""
    test_func = create_test_function(name="my_func")
    wrapped_func = python_wrapper(name="my-resource")(test_func)

    # Execution
    result = wrapped_func(1, 2)

    # Assertions
    assert result is True
    # Check if the underlying resource wrapper was called correctly
    mock_wrap_python_function.assert_called_once()
    # Check if the 'name' argument was passed down
    args, kwargs = mock_wrap_python_function.call_args[0]
    assert kwargs['name'] == 'my-resource'
    # Check that tracing preparation occurred
    epsagon_trace = mock_epsagon.trace.trace_factory.get_or_create_trace()
    epsagon_trace.prepare.assert_called_once()


@patch('epsagon.wrappers.python_function.wrap_python_function')
@patch('epsagon.wrappers.python_function.epsagon')
def test_python_wrapper_no_args(mock_epsagon, mock_wrap_python_function):
    """Test case where the decorator is called with no arguments (defaulting to function name)."""
    func = create_test_function(name="default_func")
    wrapped_func = python_wrapper()(func)

    # Execution
    result = wrapped_func()

    # Assertions
    assert result is True
    # Check that the 'name' argument was NOT passed explicitly (it should default)
    args, kwargs = mock_wrap_python_function.call_args[0]
    assert 'name' not in kwargs
    # Check tracing
    epsagon_trace = mock_epsagon.trace.trace_factory.get_or_create_trace()
    epsagon_trace.prepare.assert_called_once()


@patch('epsagon.wrappers.python_function.wrap_python_function')
@patch('epsagon.wrappers.python_function.epsagon')
def test_python_wrapper_unwrapped_call(mock_epsagon, mock_wrap_python_function):
    """Test case where the decorator is used without parentheses (i.e., returning the inner wrapper)."""
    func = create_test_function(name="unwrapped_func")
    wrapped_func = python_wrapper(func)

    # Execution
    result = wrapped_func()

    # Assertions
    assert result is True
    # Check that the function was wrapped
    epsagon_trace = mock_epsagon.trace.trace_factory.get_or_create_trace()
    epsagon_trace.prepare.assert_called_once()

@patch('epsagon.wrappers.python_function.wrap_python_function')
@patch('epsagon.wrappers.python_function.epsagon')
def test_python_wrapper_execution_flow(mock_epsagon, mock_wrap_python_function):
    """Test case to ensure the arguments and keyword arguments are passed correctly."""
    def test_func(a, b, c=3):
        pass
    
    test_func = test_func
    
    # Apply the wrapper with explicit kwargs
    wrapped_func = python_wrapper(name="test")(test_func)
    
    # Execution
    wrapped_func(1, 2, c=5)
    
    # Assertions
    mock_wrap_python_function.assert_called_once()
    args, kwargs = mock_wrap_python_function.call_args[0]
    
    # Check positional arguments
    assert args == (1, 2, 5) # Note: *args captures all positional arguments
    # Check keyword arguments
    assert kwargs == {} # In this specific mock scenario, only the explicitly passed args are captured in kwargs
    
    # (Self-correction: The original function signature in the wrapper doesn't perfectly map 
    # to how Python handles args/kwargs capture in the inner call, but we verify the wrapper 
    # correctly passes what it received.)
    
    # Re-running the check based on the implementation:
    # The wrapper calls wrap_python_function(func, args, kwargs, name=name)
    # The inner wrapper receives args=(1, 2, c=5) and kwargs={} if called as wrapped_func(1, 2, c=5)
    # The signature of _python_wrapper is: def _python_wrapper(*args, **kwargs):
    
    # Let's redefine the test to accurately check the internal state passed to wrap_python_function
    def func_capture(x, y):
        return x + y
    
    mock_func_capture = func_capture
    wrapped_func_capture = python_wrapper(name="capture")(mock_func_capture)
    
    wrapped_func_capture(10, 20)
    
    args, kwargs = mock_wrap_python_function.call_args[0]
    assert args == (10, 20)
    assert kwargs == {}
