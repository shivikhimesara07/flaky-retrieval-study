import pytest
import time
import traceback
from unittest import mock
from collections import namedtuple

# Import the function under test
from epsagon.wrappers.python_function import wrap_python_function

# Import dependencies needed for patching
# We need to mock the internal epsagon modules
import epsagon.runners.python_function
import epsagon.trace.trace_factory
import epsagon.constants
import epsagon.trace

# Mock utility function used inside the implementation
def mock_collect_container_metadata(metadata):
    pass

# Replace the real dependency with the mock in the module scope for patching
with mock.patch('epsagon.wrappers.python_function.collect_container_metadata', side_effect=mock_collect_container_metadata):
    # Patching external dependencies globally for the test suite
    @mock.patch('epsagon.trace.trace_factory.send_traces')
    @mock.patch('epsagon.trace.trace_factory.set_runner')
    @mock.patch('epsagon.trace.trace_factory.add_exception')
    @mock.patch('time.time', return_value=1678886400.0)
    @mock.patch('epsagon.wrappers.python_function.epsagon') # Patch the module-level epsagon import
    def test_successful_trace(mock_epsagon, mock_time, mock_add_exception, mock_set_runner, mock_send_traces):
        """Test case where wrapping and tracing succeed entirely."""
        
        # Setup the mock runner
        MockRunner = mock.MagicMock()
        mock_epsagon.runners.python_function.PythonRunner.return_value = MockRunner

        # The function to be wrapped
        def target_func():
            return 42

        # Execute the wrapper
        result = wrap_python_function(target_func, [], {}, name="test_func")

        # Assertions
        assert result == 42
        
        # Verify initialization and setup
        mock_epsagon.runners.python_function.PythonRunner.assert_called_once()
        mock_set_runner.assert_called_once_with(MockRunner)
        
        # Verify execution flow
        MockRunner.set_exception.assert_not_called()
        MockRunner.add_json_field.assert_called_once_with('python.function.return_value', 42)
        mock_send_traces.assert_called_once()
        mock_add_exception.assert_not_called()


    @mock.patch('epsagon.trace.trace_factory.send_traces')
    @mock.patch('epsagon.trace.trace_factory.set_runner')
    @mock.patch('epsagon.trace.trace_factory.add_exception')
    @mock.patch('time.time', return_value=1678886400.0)
    @mock.patch('epsagon.wrappers.python_function.epsagon')
    def test_runner_initialization_failure_fallback(mock_epsagon, mock_time, mock_add_exception, mock_set_runner, mock_send_traces):
        """Test case where PythonRunner fails to initialize, falling back to direct execution."""

        # Setup the mock to fail initialization
        mock_epsagon.runners.python_function.PythonRunner.side_effect = RuntimeError("Runner failed")

        # The function to be wrapped
        def target_func():
            return "fallback success"

        # Execute the wrapper
        result = wrap_python_function(target_func, [], {}, name="test_func")

        # Assertions
        assert result == "fallback success"
        
        # Verify tracing components were NOT used
        mock_epsagon.runners.python_function.PythonRunner.assert_called_once()
        mock_set_runner.assert_not_called()
        mock_send_traces.assert_not_called()
        mock_add_exception.assert_not_called()


    @mock.patch('epsagon.trace.trace_factory.send_traces')
    @mock.patch('epsagon.trace.trace_factory.set_runner')
    @mock.patch('epsagon.trace.trace_factory.add_exception')
    @mock.patch('time.time', return_value=1678886400.0)
    @mock.patch('epsagon.wrappers.python_function.epsagon')
    def test_function_execution_failure_re_raises(mock_epsagon, mock_time, mock_add_exception, mock_set_runner, mock_send_traces):
        """Test case where the wrapped function raises an exception."""

        # Setup the mock runner
        MockRunner = mock.MagicMock()
        mock_epsagon.runners.python_function.PythonRunner.return_value = MockRunner

        # The function to be wrapped
        def target_func():
            raise ValueError("Wrapped function failed")

        # Execute the wrapper and assert that the exception is re-raised
        with pytest.raises(ValueError, match="Wrapped function failed"):
            wrap_python_function(target_func, [], {}, name="test_func")

        # Verification
        MockRunner.set_exception.assert_called_once()
        mock_send_traces.assert_not_called() # Trace is not sent on failure


    @mock.patch('epsagon.trace.trace_factory.send_traces')
    @mock.patch('epsagon.trace.trace_factory.set_runner')
    @mock.patch('epsagon.trace.trace_factory.add_exception')
    @mock.patch('time.time', return_value=1678886400.0)
    @mock.patch('epsagon.wrappers.python_function.epsagon')
    def test_tracing_submission_failure_graceful(mock_epsagon, mock_time, mock_add_exception, mock_set_runner, mock_send_traces):
        """Test case where the final tracing step (send_traces) fails."""

        # Setup the mock runner
        MockRunner = mock.MagicMock()
        mock_epsagon.runners.python_function.PythonRunner.return_value = MockRunner
        
        # Make send_traces fail
        mock_send_traces.side_effect = IOError("Network failure")

        # The function to be wrapped
        def target_func():
            return "success"

        # Execute the wrapper (should not crash)
        result = wrap_python_function(target_func, [], {}, name="test_func")

        # Assertions
        assert result == "success"
        # We verify the function completed without crashing, even though send_traces failed.
        
        # Ensure the successful execution paths were hit
        MockRunner.add_json_field.assert_called_once()
        mock_send_traces.assert_called_once()


    @mock.patch('epsagon.trace.trace_factory.send_traces')
    @mock.patch('epsagon.trace.trace_factory.set_runner')
    @mock.patch('epsagon.trace.trace_factory.add_exception')
    @mock.patch('time.time', return_value=1678886400.0)
    @mock.patch('epsagon.wrappers.python_function.epsagon')
    def test_return_value_addition_failure_graceful(mock_epsagon, mock_time, mock_add_exception, mock_set_runner, mock_send_traces):
        """Test case where adding the return value to the runner fails."""

        # Setup the mock runner
        MockRunner = mock.MagicMock()
        mock_epsagon.runners.python_function.PythonRunner.return_value = MockRunner
        
        # Make add_json_field fail
        MockRunner.add_json_field.side_effect = TypeError("Metadata failure")

        # The function to be wrapped
        def target_func():
            return "success"

        # Execute the wrapper (should not crash)
        result = wrap_python_function(target_func, [], {}, name="test_func")

        # Assertions
        assert result == "success"
        
        # Ensure the function still finished and attempted to send traces
        MockRunner.add_json_field.assert_called_once()
        mock_send_traces.assert_called_once()
