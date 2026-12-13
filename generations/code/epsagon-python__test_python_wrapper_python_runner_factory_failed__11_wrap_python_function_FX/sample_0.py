import sys
import mock
import pytest
import time
import traceback
from unittest import mock
from collections import namedtuple

# Import the function under test
from epsagon.wrappers.python_function import wrap_python_function

# Import required dependencies for mocking
from epsagon import constants
from epsagon import trace as epsagon_trace

# Helper function to create a mock runner object
def create_mock_runner():
    mock_runner = mock.MagicMock()
    # Mock the resource structure needed for metadata collection
    mock_runner.resource = {'metadata': mock.MagicMock()}
    return mock_runner

@mock.patch('epsagon.trace.trace_factory.send_traces')
@mock.patch('epsagon.trace.trace_factory.add_exception')
@mock.patch('epsagon.trace.trace_factory.set_runner')
@mock.patch('epsagon.runners.python_function.PythonRunner')
@mock.patch('epsagon.wrappers.python_function.collect_container_metadata')
@mock.patch('time.time')
def test_wrap_python_function_success(mock_time, mock_collect_metadata, MockPythonRunner, mock_set_runner, mock_add_exception, mock_send_traces):
    """
    Tests the happy path: successful execution and tracing.
    """
    mock_runner = create_mock_runner()
    MockPythonRunner.return_value = mock_runner

    # Setup time mocking
    mock_time.return_value = 123.45

    # Function to be wrapped
    def mock_function(*args, **kwargs):
        return "Function Result"

    # Execute the wrapper
    result = wrap_python_function(mock_function, args=('a',), kwargs={'k': 1})

    # Assertions
    assert result == "Function Result"

    # 1. Check Runner initialization and setup
    MockPythonRunner.assert_called_once()
    mock_set_runner.assert_called_once_with(mock_runner)
    mock_collect_metadata.assert_called_once()

    # 2. Check execution and tracing completion
    mock_runner.add_json_field.assert_called_once_with('python.function.return_value', "Function Result")
    mock_send_traces.assert_called_once()
    mock_add_exception.assert_not_called()

@mock.patch('epsagon.trace.trace_factory.send_traces')
@mock.patch('epsagon.trace.trace_factory.add_exception')
@mock.patch('epsagon.trace.trace_factory.set_runner')
@mock.patch('epsagon.runners.python_function.PythonRunner')
@mock.patch('epsagon.wrappers.python_function.collect_container_metadata')
@mock.patch('time.time')
def test_wrap_python_function_runner_initialization_failure(mock_time, mock_collect_metadata, MockPythonRunner, mock_set_runner, mock_add_exception, mock_send_traces):
    """
    Tests that if PythonRunner initialization fails, the function runs directly
    and tracing is bypassed.
    """
    # Force PythonRunner to fail
    MockPythonRunner.side_effect = TypeError("Runner failed")

    # Function to be wrapped
    def mock_function(*args, **kwargs):
        return "Success despite trace failure"

    # Execute the wrapper
    result = wrap_python_function(mock_function, args=(), kwargs={})

    # Assertions
    assert result == "Success despite trace failure"

    # Check that tracing components were never called
    mock_set_runner.assert_not_called()
    mock_collect_metadata.assert_not_called()
    mock_runner = create_mock_runner() # Need a runner object if we want to check internal runner state, but since it failed initialization, we just check tracing calls.
    mock_add_exception.assert_not_called()
    mock_send_traces.assert_not_called()

@mock.patch('epsagon.trace.trace_factory.send_traces')
@mock.patch('epsagon.trace.trace_factory.add_exception')
@mock.patch('epsagon.trace.trace_factory.set_runner')
@mock.patch('epsagon.runners.python_function.PythonRunner')
@mock.patch('epsagon.wrappers.python_function.collect_container_metadata')
@mock.patch('time.time')
def test_wrap_python_function_execution_failure(mock_time, mock_collect_metadata, MockPythonRunner, mock_set_runner, mock_add_exception, mock_send_traces):
    """
    Tests that if the wrapped function raises an exception, it is logged and re-raised.
    """
    mock_runner = create_mock_runner()
    MockPythonRunner.return_value = mock_runner

    # Function to be wrapped
    def mock_function(*args, **kwargs):
        raise ValueError("Execution Failed")

    # We expect the exception to be raised
    with pytest.raises(ValueError, match="Execution Failed"):
        wrap_python_function(mock_function, args=(), kwargs={})

    # Assertions
    # Check that tracing setup occurred
    mock_set_runner.assert_called_once()

    # Check that the exception was logged on the runner
    mock_runner.set_exception.assert_called_once()

    # Check that tracing completion steps (send traces, add result) were skipped/ignored
    mock_send_traces.assert_not_called()
    mock_runner.add_json_field.assert_not_called()
    mock_add_exception.assert_not_called()


@mock.patch('epsagon.trace.trace_factory.send_traces')
@mock.patch('epsagon.trace.trace_factory.add_exception')
@mock.patch('epsagon.trace.trace_factory.set_runner')
@mock.patch('epsagon.runners.python_function.PythonRunner')
@mock.patch('epsagon.wrappers.python_function.collect_container_metadata')
@mock.patch('time.time')
def test_wrap_python_function_return_value_recording_failure(mock_time, mock_collect_metadata, MockPythonRunner, mock_set_runner, mock_add_exception, mock_send_traces):
    """
    Tests that if recording the return value fails, the failure is logged via trace_factory.add_exception.
    """
    mock_runner = create_mock_runner()
    MockPythonRunner.return_value = mock_runner

    # Force add_json_field to fail
    mock_runner.add_json_field.side_effect = RuntimeError("DB connection failed")

    # Function to be wrapped
    def mock_function(*args, **kwargs):
        return "Success"

    # Execute the wrapper
    result = wrap_python_function(mock_function, args=(), kwargs={})

    # Assertions
    assert result == "Success"
    mock_runner.add_json_field.assert_called_once()

    # Check that the failure was handled and logged
    mock_add_exception.assert_called_once()

    # Check that trace sending still happens
    mock_send_traces.assert_called_once()


@mock.patch('epsagon.trace.trace_factory.send_traces')
@mock.patch('epsagon.trace.trace_factory.add_exception')
@mock.patch('epsagon.trace.trace_factory.set_runner')
@mock.patch('epsagon.runners.python_function.PythonRunner')
@mock.patch('epsagon.wrappers.python_function.collect_container_metadata')
@mock.patch('time.time')
def test_wrap_python_function_trace_sending_failure(mock_time, mock_collect_metadata, MockPythonRunner, mock_set_runner, mock_add_exception, mock_send_traces):
    """
    Tests that if trace sending fails, the failure is silently ignored (passed over).
    """
    mock_runner = create_mock_runner()
    MockPythonRunner.return_value = mock_runner

    # Force send_traces to fail
    mock_send_traces.side_effect = IOError("Network down")

    # Function to be wrapped
    def mock_function(*args, **kwargs):
        return "Success"

    # Execute the wrapper
    result = wrap_python_function(mock_function, args=(), kwargs={})

    # Assertions
    assert result == "Success"
    mock_runner.add_json_field.assert_called_once()

    # Check that the failure was handled silently
    mock_add_exception.assert_not_called()
    # The exception raised by send_traces should have been caught and suppressed
    mock_send_traces.assert_called_once()

@mock.patch('epsagon.trace.trace_factory.send_traces')
@mock.patch('epsagon.trace.trace_factory.add_exception')
@mock.patch('epsagon.trace.trace_factory.set_runner')
@mock.patch('epsagon.runners.python_function.PythonRunner')
@mock.patch('epsagon.wrappers.python_function.collect_container_metadata')
@mock.patch('time.time')
def test_wrap_python_function_zero_arguments(mock_time, mock_collect_metadata, MockPythonRunner, mock_set_runner, mock_add_exception, mock_send_traces):
    """
    Tests wrapping a function with no arguments.
    """
    mock_runner = create_mock_runner()
    MockPythonRunner.return_value = mock_runner

    # Function to be wrapped
    def mock_function():
        return "Zero Args Success"

    # Execute the wrapper
    result = wrap_python_function(mock_function, args=(), kwargs={})

    # Assertions
    assert result == "Zero Args Success"

    # Check that the function was called correctly
    mock_runner.add_json_field.assert_called_once_with('python.function.return_value', "Zero Args Success")
    mock_send_traces.assert_called_once()
