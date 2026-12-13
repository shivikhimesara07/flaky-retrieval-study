import pytest
import mock
import builtins
import sys
import traceback
import time

# Patch the required modules for testing
# We must mock dependencies heavily since we are testing the wrapper logic, not the internal runner
with mock.patch('epsagon.runners.python_function.PythonRunner') as MockPythonRunner:
    with mock.patch('epsagon.trace.trace_factory.set_runner') as mock_set_runner:
        with mock.patch('epsagon.trace.trace_factory.add_exception') as mock_add_exception:
            with mock.patch('epsagon.trace.trace_factory.send_traces') as mock_send_traces:
                with mock.patch('epsagon.wrappers.python_function.collect_container_metadata') as mock_collect_metadata:
                    from epsagon.wrappers.python_function import wrap_python_function
                    
                    # Define the runner mock object that will be returned by PythonRunner
                    mock_runner = mock.MagicMock()
                    MockPythonRunner.return_value = mock_runner

                    # --- Helper functions for testing ---

                    def setup_mocks(mock_runner_instance):
                        """Configures necessary mock behaviors before running the function."""
                        mock_runner_instance.resource = {'metadata': {}}
                        # Ensure that we can track calls to runner methods
                        return mock_runner_instance

                    # --- Test Cases ---

    @pytest.mark.parametrize("args, kwargs, expected_result", [
        ((1, 2), {}, 3),
        ((), {'a': 1}, 1),
        ((), {}, None)
    ])
    def test_success_path(args, kwargs, expected_result):
        """Tests the happy path where the function runs successfully and tracing completes."""
        
        def mock_func(*a, **kw):
            return expected_result

        # 1. Setup
        runner = setup_mocks(mock_runner)
        
        # 2. Execute
        result = wrap_python_function(mock_func, args, kwargs)

        # 3. Assertions
        assert result == expected_result
        
        # Check tracing sequence
        MockPythonRunner.assert_called_once()
        mock_set_runner.assert_called_once()
        mock_collect_metadata.assert_called_once_with(runner.resource['metadata'])
        
        # Check finalization steps
        runner.add_json_field.assert_called_once_with('python.function.return_value', expected_result)
        mock_send_traces.assert_called_once()
        mock_add_exception.assert_not_called()


    def test_execution_failure_path():
        """Tests scenario where the wrapped function raises an exception."""
        
        # 1. Setup
        def mock_func(*a, **kw):
            raise ValueError("Execution failed")

        runner = setup_mocks(mock_runner)
        
        # 2. Execute and Assert
        with pytest.raises(ValueError, match="Execution failed"):
            wrap_python_function(mock_func, (), {})

        # 3. Assertions
        # The exception handler in the wrapper should have set the exception on the runner
        runner.set_exception.assert_called_once()
        
        # The wrapper should handle the exception during execution and then proceed to finally block
        runner.add_json_field.assert_called_once()
        mock_send_traces.assert_called_once()


    def test_setup_failure_path_execution_fallback():
        """Tests scenario where PythonRunner initialization fails, causing a fallback to direct function execution."""
        
        # 1. Setup
        
        # Force PythonRunner to raise an exception during initialization
        MockPythonRunner.side_effect = RuntimeError("Runner initialization failed")
        
        def mock_func(*a, **kw):
            # This function should be called directly when tracing fails
            return "Fallback success"

        # 2. Execute
        result = wrap_python_function(mock_func, (), {})

        # 3. Assertions
        assert result == "Fallback success"
        
        # Tracing components should be called (or attempted) once before the failure
        MockPythonRunner.assert_called_once()
        
        # Since the setup failed, the result is determined by func(*args, **kwargs)
        # The rest of the tracing mechanisms (set_runner, send_traces) should not have run in the successful path.
        mock_set_runner.assert_not_called()
        mock_collect_metadata.assert_not_called()
        # The function ran outside the tracing context, so no cleanup/send_traces should occur.
        mock_send_traces.assert_not_called()


    def test_cleanup_serialization_failure_path():
        """Tests scenario where adding the return value fails, triggering an exception logging mechanism."""
        
        # 1. Setup
        def mock_func(*a, **kw):
            return 42
        
        runner = setup_mocks(mock_runner)
        
        # Make the return value serialization fail
        mock_runner.add_json_field.side_effect = TypeError("Serialization error")

        # 2. Execute
        result = wrap_python_function(mock_func, (), {})

        # 3. Assertions
        assert result == 42
        
        # The serialization failure should be caught and logged via add_exception
        mock_runner.add_json_field.assert_called_once()
        mock_add_exception.assert_called_once()
        
        # The trace sending should still happen after the cleanup failure
        mock_send_traces.assert_called_once()


    def test_trace_sending_failure_path():
        """Tests scenario where trace sending fails, which should be handled silently."""
        
        # 1. Setup
        def mock_func(*a, **kw):
            return 100
        
        runner = setup_mocks(mock_runner)
        
        # Make the final trace sending fail
        mock_send_traces.side_effect = ConnectionError("Network failure")

        # 2. Execute
        result = wrap_python_function(mock_func, (), {})

        # 3. Assertions
        assert result == 100
        
        # Cleanup steps leading up to sending should complete
        runner.add_json_field.assert_called_once()
        
        # The final exception should be handled silently (i.e., not re-raised)
        # We check that the wrapper execution completed without raising a ConnectionError
        # (Since we are testing the internal mechanism, we check the final state)
        
        # Ensure the function returned successfully despite the final trace failure
        pass
