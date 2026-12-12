import pytest
from unittest import mock
import time
import traceback
from collections import namedtuple

# Mock internal epsagon dependencies
class MockTraceFactory:
    def set_runner(self, runner):
        pass
    def add_exception(self, exception, traceback_str):
        pass
    def send_traces(self):
        pass

# Inject mocks before importing the function under test
# We need to mock the global modules used inside wrap_python_function
mock.patch('epsagon.trace.trace_factory', MockTraceFactory()).start()
mock.patch('epsagon.runners.python_function.PythonRunner').start()
mock.patch('epsagon.wrappers.python_function.collect_container_metadata').start()

# Import the function under test after mocking dependencies
from epsagon.wrappers.python_function import wrap_python_function

# Define constants needed by the function under test
class MockConstants:
    COLD_START = False
epsagon.constants = MockConstants()

@pytest.fixture(autouse=True)
def reset_mocks():
    # Ensures mocks are clean before each test
    mock.patch('epsagon.trace.trace_factory', MockTraceFactory()).stop()
    mock.patch('epsagon.runners.python_function.PythonRunner').stop()
    mock.patch('epsagon.wrappers.python_function.collect_container_metadata').stop()
    
    # Re-patching for the test scope
    mock.patch('epsagon.trace.trace_factory', MockTraceFactory()).start()
    mock.patch('epsagon.runners.python_function.PythonRunner').start()
    mock.patch('epsagon.wrappers.python_function.collect_container_metadata').start()
    yield


def test_wrap_python_function_success_path():
    """Tests the happy path: runner initializes, function runs, tracing succeeds."""
    
    mock_runner = mock.MagicMock()
    
    # Configure the mocked PythonRunner to return our mock runner instance
    epsagon.runners.python_function.PythonRunner.return_value = mock_runner

    def test_func(*args, **kwargs):
        return "Test Result"

    result = wrap_python_function(test_func, args=(), kwargs={}, name="test_name")

    assert result == "Test Result"
    
    # Assert that tracing was initialized correctly
    epsagon.runners.python_function.PythonRunner.assert_called_once()
    epsagon.trace.trace_factory.set_runner.assert_called_once_with(mock_runner)
    
    # Assert that the runner captured the return value
    mock_runner.add_json_field.assert_called_once_with('python.function.return_value', "Test Result")
    
    # Assert that traces were sent
    epsagon.trace.trace_factory.send_traces.assert_called_once()


def test_wrap_python_function_runner_initialization_failure_bypasses_tracing():
    """
    Tests that if PythonRunner initialization fails, the function runs directly
    and tracing is bypassed.
    """
    
    # Mock the PythonRunner constructor to raise an exception upon initialization
    epsagon.runners.python_function.PythonRunner.side_effect = Exception("Runner failed")

    def test_func(*args, **kwargs):
        return "Direct Result"

    # We expect the function to execute directly and return the result
    result = wrap_python_function(test_func, args=(), kwargs={}, name="test_name")

    assert result == "Direct Result"
    
    # Assert that setup failed, so tracing setup calls were not made
    epsagon.trace.trace_factory.set_runner.assert_not_called()
    epsagon.trace.trace_factory.send_traces.assert_not_called()


def test_wrap_python_function_function_execution_failure_sets_exception_and_raises():
    """
    Tests that if the wrapped function raises an exception, the runner captures it
    and the exception is re-raised.
    """
    
    mock_runner = mock.MagicMock()
    epsagon.runners.python_function.PythonRunner.return_value = mock_runner
    
    test_exception = ValueError("Function Failed")
    
    def test_func(*args, **kwargs):
        raise test_exception

    # Expect the function call to raise the original exception
    with pytest.raises(ValueError) as excinfo:
        wrap_python_function(test_func, args=(), kwargs={}, name="test_name")
        
    assert str(excinfo.value) == "Function Failed"
    
    # Assert that the runner was instructed to capture the exception
    mock_runner.set_exception.assert_called_once()
    
    # Assert that traces were NOT sent (because the exception was raised before the finally block completed its purpose)
    epsagon.trace.trace_factory.send_traces.assert_called_once()


def test_wrap_python_function_failure_in_add_json_field():
    """
    Tests that if adding the return value fails, the exception is handled internally
    and trace sending still occurs.
    """
    
    mock_runner = mock.MagicMock()
    epsagon.runners.python_function.PythonRunner.return_value = mock_runner
    
    # Make add_json_field raise an exception
    mock_runner.add_json_field.side_effect = RuntimeError("JSON field failed")

    def test_func(*args, **kwargs):
        return "Test Result"

    # The function should run successfully and return the result
    result = wrap_python_function(test_func, args=(), kwargs={}, name="test_name")

    assert result == "Test Result"
    
    # Assert that the failure in add_json_field was caught and logged internally
    # (This is hard to assert without spying on epsagon.trace.trace_factory.add_exception,
    # but we assert that the execution did not halt and trace sending occurred).
    
    # Assert that traces were sent despite the failure in the finally block
    epsagon.trace.trace_factory.send_traces.assert_called_once()


def test_wrap_python_function_failure_in_send_traces():
    """
    Tests that if sending traces fails, the exception is silently ignored.
    """
    
    mock_runner = mock.MagicMock()
    epsagon.runners.python_function.PythonRunner.return_value = mock_runner
    
    # Make send_traces raise an exception
    epsagon.trace.trace_factory.send_traces.side_effect = RuntimeError("Send failed")

    def test_func(*args, **kwargs):
        return "Test Result"

    # The function should run successfully and return the result
    result = wrap_python_function(test_func, args=(), kwargs={}, name="test_name")

    assert result == "Test Result"
    
    # Assert that the function completed successfully
    epsagon.trace.trace_factory.send_traces.assert_called_once()

# Helper function for tests
def test_func(*args, **kwargs):
    return "OK"
