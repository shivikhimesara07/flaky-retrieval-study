import pytest
import subprocess
from unittest.mock import patch, Mock
from dzonegit import get_head

# Define the fallback SHA used by the function
FALLBACK_SHA = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"

@patch('subprocess.run')
def test_get_head_success(mock_run):
    """Tests successful retrieval of HEAD using git rev-parse."""
    
    # Setup the mock return object for success
    mock_result = Mock()
    mock_result.returncode = 0
    # Mock the stdout to contain a valid SHA
    mock_result.stdout = b"a1b2c3d4e5f67890a1b2c3d4e5f67890a1b2c3d4\n"
    mock_result.stderr = b""
    
    mock_run.return_value = mock_result
    
    # Execute the function
    result = get_head()
    
    # Assertions
    assert result == "a1b2c3d4e5f67890a1b2c3d4e5f67890a1b2c3d4"
    
    # Verify subprocess was called correctly
    mock_run.assert_called_once_with(
        ["git", "rev-parse", "--verify", "HEAD"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )

@patch('subprocess.run')
def test_get_head_failure_uncommitted(mock_run):
    """Tests handling failure when HEAD is not defined (e.g., fresh repo)."""
    
    # Setup the mock return object for failure
    mock_result = Mock()
    # Simulate git failure (e.g., HEAD not found)
    mock_result.returncode = 128 
    mock_result.stdout = b""
    mock_result.stderr = b"fatal: not a git repository"
    
    mock_run.return_value = mock_result
    
    # Execute the function
    result = get_head()
    
    # Assert that the fallback SHA is returned
    assert result == FALLBACK_SHA

@patch('subprocess.run')
def test_get_head_empty_flag_true(mock_run):
    """Tests that the fallback SHA is returned when empty=True is passed."""
    
    # We don't need to mock the run result because the check 'if not empty' prevents it from being called.
    
    # Execute the function with empty=True
    result = get_head(empty=True)
    
    # Assert that the fallback SHA is returned
    assert result == FALLBACK_SHA
    
    # Verify subprocess was never called
    mock_run.assert_not_called()

@patch('subprocess.run')
def test_get_head_failure_non_zero_returncode(mock_run):
    """Tests handling any non-zero return code from the git subprocess."""
    
    # Setup the mock return object for failure
    mock_result = Mock()
    mock_result.returncode = 1 
    mock_result.stdout = b""
    mock_result.stderr = b"some error message"
    
    mock_run.return_value = mock_result
    
    # Execute the function
    result = get_head()
    
    # Assert that the fallback SHA is returned
    assert result == FALLBACK_SHA
