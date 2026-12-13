import pytest
from unittest.mock import patch, Mock
import subprocess
from dzonegit import get_head

# The default empty tree hash returned by the function
EMPTY_TREE_HASH = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
# A mock successful commit hash
REAL_COMMIT_HASH = "a1b2c3d4e5f67890a1b2c3d4e5f67890"


@patch("dzonegit.subprocess.run")
def test_get_head_when_empty_is_true(mock_run):
    """
    Test case where empty=True forces the function to return the default empty tree hash
    without executing subprocess.run.
    """
    result = get_head(empty=True)
    
    # Assert that the subprocess was NOT called
    mock_run.assert_not_called()
    
    # Assert the correct empty hash was returned
    assert result == EMPTY_TREE_HASH


@patch("dzonegit.subprocess.run")
def test_get_head_success_returns_hash(mock_run):
    """
    Test case where 'git rev-parse HEAD' succeeds and returns a valid commit hash.
    """
    # Configure the mock run to simulate success
    mock_result = Mock()
    mock_result.returncode = 0
    # Simulate the output bytes
    mock_result.stdout = REAL_COMMIT_HASH.encode('ascii')
    mock_result.stderr = b''
    
    mock_run.return_value = mock_result

    # Execute the function
    result = get_head()

    # Assert the subprocess was called
    mock_run.assert_called_once()
    
    # Assert the correct hash was returned
    assert result == REAL_COMMIT_HASH


@patch("dzonegit.subprocess.run")
def test_get_head_failure_falls_back_to_empty_hash(mock_run):
    """
    Test case where 'git rev-parse HEAD' fails (e.g., not a git repo)
    and the function falls back to returning the default empty tree hash.
    """
    # Configure the mock run to simulate failure (non-zero return code)
    mock_result = Mock()
    mock_result.returncode = 128  # Common failure code for git commands
    mock_result.stdout = b''
    mock_result.stderr = b'fatal: not a git repository'
    
    mock_run.return_value = mock_result

    # Execute the function
    result = get_head()

    # Assert the subprocess was called
    mock_run.assert_called_once()
    
    # Assert the fallback empty hash was returned
    assert result == EMPTY_TREE_HASH
