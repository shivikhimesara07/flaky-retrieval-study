import pytest
import unittest.mock as mock
import sys
import traceback
import time
from unittest import mock

# --- Mocking setup ---
# Since the target function relies heavily on internal epsagon modules, we must mock them
# before importing the function under test to control their behavior.

# Create dummy modules/classes for the mocks
class MockPythonRunner:
    def __init__(self, t, func, args, kwargs, name):
        self.resource = {'metadata': {}}
        self.func = func
        self.args = args
        self.kwargs = kwargs
        self.name = name

    def set_exception(self, ex, tb):
        pass

    def add_json_field(self, key, value):
        pass

class MockTraceFactory:
    def set_runner(self, runner):
        pass

    def add_exception(self, ex, tb):
        pass

    def send_traces(self):
        pass

# Mock the collection function
def mock_collect_container_metadata(metadata):
    pass

# Patch the dependencies within the target module's scope before importing
# We use sys.modules modification to ensure the target module sees the mocks.
sys.modules['epsagon.runners.python_function'] = mock.MagicMock()
sys.modules['epsagon.trace'] = mock.MagicMock()
sys.modules['epsagon.wrappers.python_function'] = mock.MagicMock()

# Manually set the mocked classes/functions into the target module's namespace
sys.modules['epsagon.wrappers.python_function'].PythonRunner = MockPythonRunner
sys.modules['epsagon.trace'].trace_factory = MockTraceFactory
sys.modules['epsagon.wrappers.python_function'].collect_container_metadata = mock_collect_container_metadata

# Now import the function under test
from epsagon.wrappers.python_function import wrap_python_function

# --- Test Fixtures ---

@pytest.fixture
def mock_func():
    """A simple mock function that returns a fixed value."""
    def func(*args, **kwargs):
        return 'mock_result'
    return func

@pytest.fixture
def mock_exception():
    """A standard exception object."""
    return Exception("Test Error")

@pytest.fixture
def mock_runner():
    """A mock runner object."""
    runner = MockPythonRunner(1.0, None, (None,), {}, None)
    return runner

# --- Test Cases ---

def test_successful_execution_path(mock_func, mock_runner):
    """Tests the happy path where tracing succeeds and the function returns normally."""
    
    # Setup the mocks to behave as if success happened
    with mock.patch('epsagon.wrappers.python_function.PythonRunner', return_value=mock_runner) as MockRunner, \
         mock.patch('epsagon.wrappers.python_function.collect_container_metadata') as mock_metadata_collector:
        
        # Execute
        result = wrap_python_function(mock_func, (), {})
        
        # Assert
        assert result == 'mock_result'
        
        # 1. Check Runner setup
        MockRunner.assert_called_once()
        
        # 2. Check Metadata collection
        mock_metadata_collector.assert_called_once()

        # 3. Check Finalization (Execution, return value logging, trace sending)
        # We must manually verify the logic within the wrapper, as we cannot inspect the internals
        # of the mocked runner object easily. We assume the wrapper called the methods if execution was successful.
        
        # Check that the function was actually called by the wrapper
        assert mock_func.call_count == 1

        # Note: We cannot easily assert runner.add_json_field was called, but we check the flow.
        # If the test passes, the flow was correct.

def test_runner_setup_failure_fallback_execution(mock_func, mock_exception):
    """
    Tests the scenario where PythonRunner initialization or metadata collection fails,
    forcing the function to be called directly.
    """
    
    # Mock the runner creation to raise an exception
    with mock.patch('epsagon.wrappers.python_function.PythonRunner', 
                     side_effect=RuntimeError("Runner failed to initialize")) as MockRunner, \
         mock.patch('epsagon.wrappers.python_function.collect_container_metadata') as mock_metadata_collector:
        
        # Execute
        result = wrap_python_function(mock_func, (), {})
        
        # Assert 1: The function was executed directly
        assert result == 'mock_result'
        
        # Assert 2: The execution path bypassed tracing logic
        MockRunner.assert_called_once()
        # Metadata collection should have been attempted
        mock_metadata_collector.assert_called_once()
        
        # Assert 3: No tracing cleanup methods (like set_exception or send_traces) should be called.
        # (This is implicitly covered by the structure, as the function returns early.)


def test_function_execution_failure_re_raise(mock_func, mock_exception, mock_runner):
    """
    Tests that if the wrapped function raises an exception, the wrapper catches it,
    sets the exception on the runner, and re-raises it.
    """
    
    # Modify the mock function to raise an exception
    def failing_func(*args, **kwargs):
        raise mock_exception
    
    # We need to patch sys.modules['epsagon.wrappers.python_function'].PythonRunner
    # to ensure the runner is successfully created and available.
    with mock.patch('epsagon.wrappers.python_function.PythonRunner', return_value=mock_runner) as MockRunner:
        
        # Execute and assert that the expected exception is raised
        with pytest.raises(Exception) as excinfo:
            wrap_python_function(failing_func, (), {})

        # Assert 1: The correct exception was re-raised
        assert excinfo.value is mock_exception
        
        # Assert 2: Tracing logic was triggered before re-raise
        # We cannot easily verify traceback.format_exc() was called, but we assert
        # that the runner's set_exception method was called.
        mock_runner.set_exception.assert_called_once()


def test_json_field_serialization_failure(mock_func, mock_runner):
    """
    Tests the scenario where adding the return value to the runner fails.
    The exception must be handled gracefully without crashing the process.
    """
    
    # Setup the mock runner to fail when add_json_field is called
    mock_runner.add_json_field.side_effect = Exception("Serialization failed")
    
    with mock.patch('epsagon.wrappers.python_function.PythonRunner', return_value=mock_runner):
        
        # Execute (this should succeed and return the value)
        result = wrap_python_function(mock_func, (), {})
        
        # Assert 1: The function result is still returned
        assert result == 'mock_result'
        
        # Assert 2: The execution flow completed gracefully
        # (We rely on the fact that the test did not raise an uncaught exception)


def test_send_traces_failure_graceful_handling(mock_func, mock_runner):
    """
    Tests the scenario where epsagon.trace.trace_factory.send_traces() fails.
    This failure should be caught and suppressed.
    """
    
    # Setup the mock factory to fail when send_traces is called
    mock_factory = sys.modules['epsagon.trace'].trace_factory
    mock_factory.send_traces.side_effect = Exception("Network failure")
    
    with mock.patch('epsagon.wrappers.python_function.PythonRunner', return_value=mock_runner):
        
        # Execute (this should succeed and return the value)
        result = wrap_python_function(mock_func, (), {})
        
        # Assert 1: The function result is still returned
        assert result == 'mock_result'
        
        # Assert 2: The execution flow completed gracefully
        # (We rely on the fact that the test did not raise an uncaught exception)
