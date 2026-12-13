import sys
import mock
import pytest
import traceback
from unittest import mock
from collections import namedtuple

# We must import the function under test
from epsagon.wrappers.python_function import wrap_python_function

# Since the function relies on other modules (epsagon.runners.python_function, epsagon.trace),
# we need to mock them globally for the tests.

# Mock classes/objects needed for the function logic
MockPythonRunner = mock.MagicMock()
MockTraceFactory = mock.MagicMock()
MockResource = {'metadata': {}} # Minimal metadata structure

# Patching the necessary modules
@mock.patch('epsagon.trace.trace_factory', MockTraceFactory)
@mock.patch('epsagon.wrappers.python_function.collect_container_metadata')
@mock.patch('epsagon.runners.python_function.PythonRunner', autospec=True)
def test_wrap_python_function_success(MockPythonRunner, mock_collect_metadata):
    """Test successful execution and trace logging."""
    
    # Setup: Create a mock runner instance
    mock_runner = MockPythonRunner.return_value
    
    def mock_func():
        return 42

    # Execute the wrapper
    result = wrap_python_function(mock_func, (), {}, name="test_func")

    # Assertions
    assert result == 42
    
    # Check if the runner was initialized
    MockPythonRunner.assert_called_once()
    
    # Check if tracing started
    MockTraceFactory.set_runner.assert_called_once()
    
    # Check if the return value was logged
    mock_runner.add_json_field.assert_called_once_with('python.function.return_value', 42)
    
    # Check if traces were sent
    MockTraceFactory.send_traces.assert_called_once()


@mock.patch('epsagon.trace.trace_factory.add_exception')
@mock.patch('epsagon.trace.trace_factory.send_traces')
@mock.patch('epsagon.runners.python_function.PythonRunner', autospec=True)
def test_wrap_python_function_runner_init_failure(MockPythonRunner, mock_send_traces, mock_add_exception):
    """Test case where PythonRunner fails to initialize, resulting in direct execution."""
    
    # Setup: Make PythonRunner constructor raise an error
    MockPythonRunner.side_effect = ValueError("Failed to initialize runner")
    
    def mock_func():
        return "Direct success"

    # Execute the wrapper
    result = wrap_python_function(mock_func, (), {}, name="test_func")

    # Assertions
    assert result == "Direct success"

    # Check that tracing components were skipped
    MockTraceFactory.set_runner.assert_not_called()
    mock_send_traces.assert_not_called()
    mock_add_exception.assert_not_called()


@mock.patch('epsagon.trace.trace_factory.add_exception')
@mock.patch('epsagon.trace.trace_factory.send_traces')
@mock.patch('epsagon.runners.python_function.PythonRunner', autospec=True)
def test_wrap_python_function_exception_handling(MockPythonRunner, mock_send_traces, mock_add_exception):
    """Test case where the wrapped function raises an exception."""
    
    # Setup: Mock runner
    mock_runner = MockPythonRunner.return_value
    
    def mock_func():
        raise RuntimeError("Function failed")

    # The test must catch the raised exception
    with pytest.raises(RuntimeError, match="Function failed"):
        wrap_python_function(mock_func, (), {}, name="test_func")
        
    # Assertions
    # Check that the exception was recorded in the runner
    mock_runner.set_exception.assert_called_once()
    
    # Check that tracing finished (even if the function failed)
    mock_send_traces.assert_called_once()


@mock.patch('epsagon.trace.trace_factory.add_exception')
@mock.patch('epsagon.trace.trace_factory.send_traces')
@mock.patch('epsagon.runners.python_function.PythonRunner', autospec=True)
def test_wrap_python_function_finally_logging_failure(MockPythonRunner, mock_send_traces, mock_add_exception):
    """Test case where logging the return value fails, leading to tracing exception."""
    
    # Setup: Mock runner
    mock_runner = MockPythonRunner.return_value
    
    # Force runner.add_json_field to raise an exception
    mock_runner.add_json_field.side_effect = ValueError("Metadata logging failed")
    
    def mock_func():
        return 10
    
    # Execute the wrapper
    result = wrap_python_function(mock_func, (), {}, name="test_func")

    # Assertions
    assert result == 10
    
    # Check that the logging failure triggered the trace exception handler
    mock_add_exception.assert_called_once()
    
    # Check that traces were still sent after the logging failure
    mock_send_traces.assert_called_once()


@mock.patch('epsagon.trace.trace_factory.add_exception')
@mock.patch('epsagon.trace.trace_factory.send_traces')
@mock.patch('epsagon.runners.python_function.PythonRunner', autospec=True)
def test_wrap_python_function_final_trace_send_failure(MockPythonRunner, mock_send_traces, mock_add_exception):
    """Test case where send_traces fails, but execution continues gracefully."""

    # Setup: Mock runner
    mock_runner = MockPythonRunner.return_value
    
    # Force send_traces to raise an exception
    mock_send_traces.side_effect = ConnectionError("Trace service is down")

    def mock_func():
        return 5
    
    # Execute the wrapper
    result = wrap_python_function(mock_func, (), {}, name="test_func")
    
    # Assertions
    assert result == 5
    
    # Check that add_json_field succeeded (it didn't fail here)
    mock_runner.add_json_field.assert_called_once()
    
    # Check that the failure during send_traces did NOT trigger add_exception
    mock_add_exception.assert_not_called()
