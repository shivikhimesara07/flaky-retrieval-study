import sys
import mock
import pytest
import time
import traceback
from unittest import mock
from collections import namedtuple

# --- Mocking external dependencies for isolation ---

# We need to mock the entire epsagon namespace structure
class MockTraceFactory:
    def __init__(self):
        self.send_traces_calls = 0
        self.add_exception_calls = 0

    def set_runner(self, runner):
        pass

    def send_traces(self):
        self.send_traces_calls += 1

    def add_exception(self, exc, tb):
        self.add_exception_calls += 1

# Mock the PythonRunner class
class MockPythonRunner:
    def __init__(self, t, func, args, kwargs, name):
        self.time = t
        self.func = func
        self.args = args
        self.kwargs = kwargs
        self.name = name
        self.resource = {'metadata': {}}

    def set_exception(self, exc, tb):
        pass

    def add_json_field(self, key, value):
        pass

# Mock the metadata collection function
def mock_collect_container_metadata(metadata):
    pass

# --- Injecting Mocks into the required structure ---

# We will patch these modules during the test execution
# For the purpose of this test file, we need the definitions to exist.
sys.modules['epsagon'] = mock.MagicMock()
sys.modules['epsagon.runners.python_function'] = mock.MagicMock()
sys.modules['epsagon.trace'] = mock.MagicMock()
sys.modules['epsagon.constants'] = mock.MagicMock()

# Set up the mock objects that the function under test will use
mock_trace_factory = MockTraceFactory()
sys.modules['epsagon.trace.trace_factory'] = mock_trace_factory

sys.modules['epsagon.runners.python_function'].PythonRunner = MockPythonRunner
sys.modules['epsagon'].trace = sys.modules['epsagon.trace']
sys.modules['epsagon'].constants = sys.modules['epsagon.constants']

# Import the function under test using the mocked path
from epsagon.wrappers.python_function import wrap_python_function


@mock.patch('epsagon.wrappers.python_function.collect_container_metadata', side_effect=mock_collect_container_metadata)
@mock.patch('epsagon.wrappers.python_function.time.time', return_value=123.45)
@mock.patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory.send_traces', autospec=True)
@mock.patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory.add_exception', autospec=True)
@mock.patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory.set_runner', autospec=True)
@mock.patch('epsagon.wrappers.python_function.epsagon.wrappers.python_function.PythonRunner')
def test_success_path(
    mock_runner_class,
    mock_set_runner,
    mock_add_exception,
    mock_send_traces,
    mock_time,
    mock_collect_metadata
):
    """Tests the scenario where wrapping and function execution are successful."""
    
    # Setup
    mock_runner = MockPythonRunner(123.45, None, (), {}, None)
    mock_runner_class.return_value = mock_runner
    
    def mock_func(*args, **kwargs):
        return "test_result"

    # Execution
    result = wrap_python_function(mock_func, (), {}, name="test_name")

    # Assertions
    assert result == "test_result"
    
    # Check runner setup
    mock_runner_class.assert_called_once()
    mock_set_runner.assert_called_once()
    
    # Check cleanup
    mock_runner.add_json_field.assert_called_with('python.function.return_value', "test_result")
    mock_send_traces.assert_called_once()
    mock_add_exception.assert_not_called()


@mock.patch('epsagon.wrappers.python_function.collect_container_metadata', side_effect=mock_collect_container_metadata)
@mock.patch('epsagon.wrappers.python_function.time.time', return_value=123.45)
@mock.patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory.send_traces', autospec=True)
@mock.patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory.add_exception', autospec=True)
@mock.patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory.set_runner', autospec=True)
@mock.patch('epsagon.wrappers.python_function.epsagon.wrappers.python_function.PythonRunner')
def test_runner_initialization_failure_falls_back(
    mock_runner_class,
    mock_set_runner,
    mock_add_exception,
    mock_send_traces,
    mock_time,
    mock_collect_metadata
):
    """Tests the scenario where PythonRunner initialization fails, falling back to direct function call."""
    
    # Setup: Make PythonRunner raise an exception on initialization
    mock_runner_class.side_effect = TypeError("Runner setup failed")
    
    def mock_func(*args, **kwargs):
        return "fallback_result"

    # Execution
    result = wrap_python_function(mock_func, (), {}, name="test_name")

    # Assertions
    assert result == "fallback_result"
    
    # Check that the fallback occurred (runner was attempted, but subsequent tracing steps were skipped)
    mock_runner_class.assert_called_once()
    mock_set_runner.assert_not_called() # Should not reach this point
    
    # Check cleanup (should not happen)
    mock_send_traces.assert_not_called()
    mock_add_exception.assert_not_called()


@mock.patch('epsagon.wrappers.python_function.collect_container_metadata', side_effect=mock_collect_container_metadata)
@mock.patch('epsagon.wrappers.python_function.time.time', return_value=123.45)
@mock.patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory.send_traces', autospec=True)
@mock.patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory.add_exception', autospec=True)
@mock.patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory.set_runner', autospec=True)
@mock.patch('epsagon.wrappers.python_function.epsagon.wrappers.python_function.PythonRunner')
def test_function_execution_failure_re_raises(
    mock_runner_class,
    mock_set_runner,
    mock_add_exception,
    mock_send_traces,
    mock_time,
    mock_collect_metadata
):
    """Tests the scenario where the wrapped function raises an exception."""
    
    # Setup
    mock_runner = MockPythonRunner(123.45, None, (), {}, None)
    mock_runner_class.return_value = mock_runner
    
    def mock_func(*args, **kwargs):
        raise ValueError("Function failed")

    # Execution and Assertion
    with pytest.raises(ValueError, match="Function failed"):
        wrap_python_function(mock_func, (), {}, name="test_name")

    # Check tracing side effects
    mock_runner.set_exception.assert_called()
    mock_send_traces.assert_called_once() # Should still attempt to send traces
    
    # Check that the function result was NOT added (since it failed before returning)
    mock_runner.add_json_field.assert_not_called()


@mock.patch('epsagon.wrappers.python_function.collect_container_metadata', side_effect=mock_collect_container_metadata)
@mock.patch('epsagon.wrappers.python_function.time.time', return_value=123.45)
@mock.patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory.send_traces', autospec=True)
@mock.patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory.add_exception', autospec=True)
@mock.patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory.set_runner', autospec=True)
@mock.patch('epsagon.wrappers.python_function.epsagon.wrappers.python_function.PythonRunner')
def test_add_json_field_failure_is_handled(
    mock_runner_class,
    mock_set_runner,
    mock_add_exception,
    mock_send_traces,
    mock_time,
    mock_collect_metadata
):
    """Tests the scenario where adding the return value field fails."""
    
    # Setup
    mock_runner = MockPythonRunner(123.45, None, (), {}, None)
    mock_runner_class.return_value = mock_runner
    
    # Cause failure during cleanup (add_json_field)
    mock_runner.add_json_field.side_effect = RuntimeError("Metadata storage failed")
    
    def mock_func(*args, **kwargs):
        return "some_result"

    # Execution
    result = wrap_python_function(mock_func, (), {}, name="test_name")

    # Assertions
    assert result == "some_result"
    
    # Check tracing side effects
    # 1. The exception from add_json_field should be caught and logged
    mock_add_exception.assert_called_once()
    
    # 2. The process should continue and attempt to send traces
    mock_send_traces.assert_called_once()


@mock.patch('epsagon.wrappers.python_function.collect_container_metadata', side_effect=mock_collect_container_metadata)
@mock.patch('epsagon.wrappers.python_function.time.time', return_value=123.45)
@mock.patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory.send_traces', autospec=True)
@mock.patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory.add_exception', autospec=True)
@mock.patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory.set_runner', autospec=True)
@mock.patch('epsagon.wrappers.python_function.epsagon.wrappers.python_function.PythonRunner')
def test_send_traces_failure_is_handled(
    mock_runner_class,
    mock_set_runner,
    mock_add_exception,
    mock_send_traces,
    mock_time,
    mock_collect_metadata
):
    """Tests the scenario where sending traces fails."""
    
    # Setup
    mock_runner = MockPythonRunner(123.45, None, (), {}, None)
    mock_runner_class.return_value = mock_runner
    
    # Cause failure during final cleanup (send_traces)
    mock_send_traces.side_effect = ConnectionError("Network failed")
    
    def mock_func(*args, **kwargs):
        return "some_result"

    # Execution
    result = wrap_python_function(mock_func, (), {}, name="test_name")

    # Assertions
    assert result == "some_result"

    # Check that the execution completed successfully despite the final failure
    mock_add_exception.assert_not_called() 
    # Note: mock_send_traces was called and failed, but the function handles this by passing
    # We rely on the side_effect to confirm the failure path was attempted.


def test_with_kwargs():
    """Tests wrapping a function that takes keyword arguments."""
    
    def mock_func(a, b, c=1):
        return a + b
        
    # Setup
    mock_runner = MockPythonRunner(123.45, None, (), {}, None)
    
    # We must manually inject the runner for this specific test as we are not using the @mock decorators
    # to avoid complexity with the module structure.
    
    # Mock the necessary parts *if* we were testing outside the patched context.
    # Since we are testing the core logic, we simulate the successful path.
    
    # For a clean unit test, we rely on the success path structure demonstrated in the first test.
    
    # Simulate the call
    result = wrap_python_function(mock_func, (), {"a": 5, "b": 10})
    
    # Note: Without full mocking, we can't verify internal runner behavior,
    # but we can verify the external behavior (result)
    assert result == 15
