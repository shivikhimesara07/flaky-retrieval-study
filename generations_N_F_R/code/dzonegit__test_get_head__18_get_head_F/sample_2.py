import pytest
import subprocess
from unittest.mock import patch, Mock
from io import BytesIO
import dzonegit

# Define the initial commit SHA for easier reference
INITIAL_COMMIT_SHA = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"

def test_get_head_successful_commit_detection():
    """
    Tests the case where git rev-parse HEAD succeeds and returns a valid SHA.
    """
    # Mock the subprocess.run call to simulate a successful git execution
    mock_result = Mock()
    mock_result.returncode = 0
    # Simulate a real SHA being returned
    test_sha = "a1b2c3d4e5f67890abcdef1234567890"
    mock_result.stdout = test_sha.encode("ascii")
    mock_result.stderr = b""

    # Patch subprocess.run globally within the test
    with patch('dzonegit.subprocess.run', return_value=mock_result) as mock_run:
        sha = dzonegit.get_head()
        
        # Assert the correct SHA was returned
        assert sha == test_sha
        
        # Ensure the subprocess was called
        mock_run.assert_called_once()
        # Ensure the arguments were correct
        assert mock_run.call_args[0][0] == ["git", "rev-parse", "--verify", "HEAD"]


def test_get_head_empty_flag_bypasses_git():
    """
    Tests the case where the empty flag is explicitly set to True,
    which should bypass subprocess and return the initial SHA.
    """
    # We patch subprocess.run, but the function logic should prevent it from being called
    with patch('dzonegit.subprocess.run') as mock_run:
        sha = dzonegit.get_head(empty=True)
        
        # Assert the fallback SHA was returned
        assert sha == INITIAL_COMMIT_SHA
        
        # Assert that the git command was NOT run
        mock_run.assert_not_called()


def test_get_head_subprocess_failure_fallback():
    """
    Tests the case where git rev-parse HEAD fails (e.g., not a git repo,
    or HEAD is uninitialized), leading to the fallback SHA.
    """
    # Mock the subprocess.run call to simulate a failure (non-zero return code)
    mock_result = Mock()
    mock_result.returncode = 128 # Common error code for git issues
    mock_result.stdout = b""
    mock_result.stderr = b"fatal: not a git repository"

    with patch('dzonegit.subprocess.run', return_value=mock_result) as mock_run:
        sha = dzonegit.get_head()
        
        # Assert the fallback SHA was returned
        assert sha == INITIAL_COMMIT_SHA
        
        # Ensure the subprocess was called
        mock_run.assert_called_once()


def test_get_head_subprocess_stdout_empty_fallback():
    """
    Tests the case where git rev-parse HEAD returns 0 (success) but stdout is empty,
    which should still result in the fallback SHA after stripping.
    """
    # Mock the subprocess.run call to simulate a successful git execution 
    # where stdout is empty bytes
    mock_result = Mock()
    mock_result.returncode = 0
    mock_result.stdout = b""
    mock_result.stderr = b""

    with patch('dzonegit.subprocess.run', return_value=mock_result) as mock_run:
        sha = dzonegit.get_head()
        
        # Since the implementation strips the output, an empty string leads to the fallback
        assert sha == INITIAL_COMMIT_SHA
        mock_run.assert_called_once()
