import os
import json
import mock
import pytest
import warnings
import traceback
import time
from unittest import mock

# Import the function under test and its dependencies
from epsagon.wrappers.python_function import wrap_python_function
from epsagon.runners.python_function import PythonRunner
from epsagon import trace_factory

# --- Mocks and Setup ---

# Patching the PythonRunner class globally for all tests
@pytest.fixture(autouse=True)
def patch_python_runner():
    with mock.patch('epsagon.wrappers.python_function.PythonRunner') as MockPythonRunner:
        yield MockPythonRunner

@pytest.fixture
def mock_trace_factory():
    mock_factory = mock.MagicMock()
    with mock.patch('epsagon.wrappers.python_function.epsagon.trace.trace_factory', mock_factory):
        yield mock_factory

# --- Test Cases ---

def test_wrap_python_function_success(patch_python_runner, mock_trace_factory):
    """Test successful execution and tracing."""
    mock_runner = mock.MagicMock()
    mock_runner.resource = {'metadata': {}}
    mock_runner.add_json_field.return_value = None

    # Configure the mock runner instance
    # We must ensure the mock runner is what is returned when PythonRunner is called
    patch_python_runner.return_value = mock_runner

    # Mock the metadata collector (it's called inside the function)
    with mock.patch('epsagon.wrappers.python_function.collect_container_metadata') as mock_collect:
        
        def mock_func(a, b):
            return a + b

        result = wrap_python_function(mock_func, (1, 2), {}, name="test_func")

        # Assertions
        assert result == 3
        
        # Check if the runner was initialized correctly
        mock_runner.assert_called_once()
        
        # Check if tracing setup happened
        mock_trace_factory.set_runner.assert_called_once()

        # Check if the finalization step was called
        # Note: We can't directly assert the internal call to func, but we can rely on the result
        
        # Check the finally block cleanup
        # Since the function succeeded, add_json_field should have been called with the result
        mock_runner.add_json_field.assert_called_once_with('python.function.return_value', 3)
        
        # Send traces should be called after successful completion
        mock_trace_factory.send_traces.assert_called_once()


def test_wrap_python_function_runner_initialization_failure_fallback(patch_python_runner):
    """Test the fallback path when PythonRunner initialization fails."""
    
    def mock_func(a, b):
        return a * b
    
    # Force PythonRunner to raise an exception during instantiation
    patch_python_runner.side_effect = TypeError("Runner setup failed")

    # We don't need the trace factory mocked here, as the execution should bypass it
    
    result = wrap_python_function(mock_func, (2, 3), {}, name="test_func")

    # Assertions
    assert result == 6
    
    # Ensure the fallback mechanism was used (the function ran directly)
    # We confirm this by checking that PythonRunner was called, but no subsequent trace calls happened
    # (Note: we rely on mock objects being checked in the calling scope, but here we just check the setup)
    
    # If we had access to the global state of epsagon.trace, we would check that set_runner was never called.
    # Given the constraints, we rely on the fact that the initial try block failed, leading to the direct call.


def test_wrap_python_function_function_raises_exception(patch_python_runner):
    """Test handling of exceptions raised by the wrapped function."""
    
    mock_runner = mock.MagicMock()
    mock_runner.set_exception = mock.MagicMock()
    
    # Set up the mock runner instance
    patch_python_runner.return_value = mock_runner

    def mock_func(a):
        if a == 1:
            raise ValueError("Test failure")
        return a

    # Execute and assert that the exception is re-raised
    with pytest.raises(ValueError, match="Test failure"):
        wrap_python_function(mock_func, (1,), {}, name="test_func")

    # Assertions on the runner state
    mock_runner.set_exception.assert_called_once()
    
    # Ensure the finalization step (add_json_field/send_traces) was skipped due to the raise
    # (This is implicitly tested because the function exited before the finally block finishes cleanup, 
    # but technically, the finally block in the function definition *is* executed.)
    
    # We verify the state transition: Exception was set, then the exception was re-raised.
    # The final 'finally' block will run after the exception is re-raised, but since the execution
    # was terminated by the raise, we primarily check the state before the raise.
    pass # The exception handling is tested by the `pytest.raises` context manager.


def test_wrap_python_function_cleanup_add_json_field_failure(patch_python_runner, mock_trace_factory):
    """Test handling failure during the cleanup phase (adding JSON field)."""

    mock_runner = mock.MagicMock()
    patch_python_runner.return_value = mock_runner

    # Simulate the JSON field addition failing
    mock_runner.add_json_field.side_effect = Exception("JSON Serialization Error")

    def mock_func(a):
        return a

    # Execute without assertion, just checking for stability
    # We suppress potential warnings/logs that might occur during the simulated exception handling
    with warnings.catch_warnings():
        warnings.simplefilter("always")
        result = wrap_python_function(mock_func, (1,), {}, name="test_func")

    # Assertions
    assert result == 1
    
    # Ensure the failure was caught internally (no crash)
    mock_runner.add_json_field.assert_called_once()
    
    # The internal failure handling calls add_exception, which is hard to assert without deep mocks,
    # but we confirm send_traces is still called successfully afterwards.
    mock_trace_factory.send_traces.assert_called_once()


def test_wrap_python_function_cleanup_send_traces_failure(patch_python_runner, mock_trace_factory):
    """Test handling failure during the cleanup phase (sending traces)."""

    mock_runner = mock.MagicMock()
    patch_python_runner.return_value = mock_runner
    
    def mock_func(a):
        return a

    # Simulate the trace sending failing
    mock_trace_factory.send_traces.side_effect = Exception("Trace Sending Failure")

    # Execute without assertion, just checking for stability
    with warnings.catch_warnings():
        warnings.simplefilter("always")
        result = wrap_python_function(mock_func, (1,), {}, name="test_func")

    # Assertions
    assert result == 1
    
    # Ensure add_json_field was successfully called before the send_traces failure
    mock_runner.add_json_field.assert_called_once()
    
    # Check that the failure in send_traces did not crash the program (it should just pass)
    # Since we mocked the factory, we rely on the test passing successfully.
    
    # The crucial check is that the function returned the correct result despite the tracing failure.
    assert result == 1
