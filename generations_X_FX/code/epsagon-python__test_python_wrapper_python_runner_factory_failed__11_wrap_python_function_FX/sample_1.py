import sys
import mock
import pytest
import time
import traceback
from unittest.mock import MagicMock, patch

# Import the function under test
from epsagon.wrappers.python_function import wrap_python_function

# Mock dependencies used by the function
# Since epsagon is a project, we need to patch its internal modules/objects.

# Mock PythonRunner
MockPythonRunner = MagicMock()

# Mock Trace Factory
MockTraceFactory = MagicMock()

# Mock Metadata Collector
def mock_collect_container_metadata(metadata):
    pass

# Mock Constants
class MockConstants:
    COLD_START = False

# Set up patching environment
@pytest.fixture(autouse=True)
def setup_mocks():
    with patch('epsagon.runners.python_function.PythonRunner', MockPythonRunner) as mock_runner, \
         patch('epsagon.trace.trace_factory', MockTraceFactory) as mock_trace_factory, \
         patch('epsagon.trace.trace_factory.set_runner', return_value=None) as mock_set_runner, \
         patch('epsagon.trace.trace_factory.add_exception', return_value=None) as mock_add_exception, \
         patch('epsagon.constants', MockConstants) as mock_constants, \
         patch('epsagon.wrappers.python_function.collect_container_metadata', side_effect=mock_collect_container_metadata) as mock_metadata_collector:

        # Ensure initial state for trace factory methods
        MockTraceFactory.send_traces.reset_mock()
        MockTraceFactory.add_exception.reset_mock()

        yield mock_runner, mock_trace_factory, mock_set_runner, mock_add_exception

# =============================================================================
# Test Cases
# =============================================================================

def test_wrap_python_function_successful_execution(setup_mocks):
    mock_runner, mock_trace_factory, _, _ = setup_mocks
    
    test_func = MagicMock(return_value="test_result")
    args = (1, 2)
    kwargs = {'k': 'v'}
    name = 'test_name'

    # 1. Execute the wrapper
    result = wrap_python_function(test_func, args, kwargs, name)

    # 2. Assert function was called
    test_func.assert_called_once_with(*args, **kwargs)

    # 3. Assert tracing setup occurred
    time.time.assert_called() # Implicitly called by PythonRunner init
    mock_runner.assert_called_once_with(
        mock.ANY, test_func, args, kwargs, name=name
    )
    mock_trace_factory.set_runner.assert_called_once_with(mock_runner)
    
    # 4. Assert post-execution steps
    # Runner should record the return value
    mock_runner.add_json_field.assert_called_once_with('python.function.return_value', "test_result")
    
    # Traces should be sent
    mock_trace_factory.send_traces.assert_called_once()
    
    # 5. Assert result is correct
    assert result == "test_result"

def test_wrap_python_function_runner_initialization_failure_fallback(setup_mocks):
    mock_runner, _, _, _ = setup_mocks
    
    # Simulate PythonRunner initialization failure
    mock_runner.side_effect = TypeError("Runner setup failed")
    
    test_func = MagicMock(return_value="fallback_result")
    args = (1, 2)
    kwargs = {}
    
    # 1. Execute the wrapper
    result = wrap_python_function(test_func, args, kwargs)

    # 2. Assert function was called directly (fallback path)
    test_func.assert_called_once_with(*args, **kwargs)

    # 3. Assert tracing setup did NOT occur
    mock_runner.assert_called_once() # Called, but failed
    mock_trace_factory.set_runner.assert_not_called()
    
    # 4. Assert tracing cleanup did NOT occur
    mock_runner.add_json_field.assert_not_called()
    mock_trace_factory.send_traces.assert_not_called()

    # 5. Assert result is correct
    assert result == "fallback_result"


def test_wrap_python_function_function_raises_exception(setup_mocks):
    mock_runner, mock_trace_factory, _, mock_add_exception = setup_mocks
    
    exception = ValueError("Function failed")
    
    # Configure test function to raise an exception
    test_func = MagicMock(side_effect=exception)
    args = (1,)
    kwargs = {}

    # 1. Execute the wrapper (should raise the exception)
    with pytest.raises(ValueError) as excinfo:
        wrap_python_function(test_func, args, kwargs)

    # 2. Assert function was called
    test_func.assert_called_once_with(*args)

    # 3. Assert tracing handling
    # The runner must record the exception
    mock_runner.set_exception.assert_called_once()
    
    # The result should not be added if an exception occurs
    mock_runner.add_json_field.assert_not_called()
    
    # Traces should still be sent after failure
    mock_trace_factory.send_traces.assert_called_once()


def test_wrap_python_function_post_execution_metadata_failure(setup_mocks):
    mock_runner, mock_trace_factory, _, mock_add_exception = setup_mocks
    
    test_func = MagicMock(return_value="successful_result")
    args = (1,)
    kwargs = {}
    
    # Simulate failure when adding return value to the runner
    mock_runner.add_json_field.side_effect = RuntimeError("DB connection lost")

    # 1. Execute the wrapper
    result = wrap_python_function(test_func, args, kwargs)

    # 2. Assert function ran successfully and result was returned
    test_func.assert_called_once()
    assert result == "successful_result"

    # 3. Assert failure was logged via trace factory
    mock_add_exception.assert_called_once()
    
    # 4. Assert tracing cleanup (sending traces) still occurs
    mock_trace_factory.send_traces.assert_called_once()


def test_wrap_python_function_post_execution_send_traces_failure(setup_mocks):
    mock_runner, mock_trace_factory, _, _ = setup_mocks

    test_func = MagicMock(return_value="successful_result")
    args = (1,)
    kwargs = {}
    
    # Simulate failure when sending traces
    mock_trace_factory.send_traces.side_effect = ConnectionError("Network down")

    # 1. Execute the wrapper
    result = wrap_python_function(test_func, args, kwargs)

    # 2. Assert function ran successfully and result was returned
    test_func.assert_called_once()
    assert result == "successful_result"

    # 3. Assert runner successfully recorded the result before the failure
    mock_runner.add_json_field.assert_called_once()

    # 4. Assert traces were attempted to be sent
    mock_trace_factory.send_traces.assert_called_once()

def test_wrap_python_function_successful_execution_with_no_args(setup_mocks):
    mock_runner, mock_trace_factory, _, _ = setup_mocks

    test_func = MagicMock(return_value=None)
    args = ()
    kwargs = {}
    
    # 1. Execute the wrapper
    result = wrap_python_function(test_func, args, kwargs)

    # 2. Assert function was called
    test_func.assert_called_once_with()

    # 3. Assert post-execution steps
    mock_runner.add_json_field.assert_called_once_with('python.function.return_value', None)
    mock_trace_factory.send_traces.assert_called_once()
    
    # 4. Assert result is correct
    assert result is None
