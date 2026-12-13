import pytest
import subprocess
from unittest.mock import patch, Mock
from dzonegit import get_head

# Define the expected initial commit hash used in the function
INITIAL_COMMIT_HASH = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"

def mock_subprocess_run(returncode: int, stdout_data: str = b""):
    """
    Helper function to create a mock subprocess.CompletedProcess object.
    """
    mock_result = Mock()
    mock_result.returncode = returncode
    mock_result.stdout = stdout_data
    mock_result.stderr = b""
    return mock_result


@patch('dzonegit.subprocess.run')
def test_get_head_success(mock_run):
    """
    Test case where git is initialized and HEAD is found successfully.
    """
    # Setup the mock to simulate a successful git call
    expected_hash = "a1b2c3d4e5f67890abcdef0123456789"
    mock_run.return_value = mock_subprocess_run(returncode=0, stdout_data=f"{expected_hash}\n".encode('ascii'))

    # Execute the function
    result = get_head(empty=False)

    # Assertions
    assert result == expected_hash
    # Check that the command was called correctly
    mock_run.assert_called_once()


@patch('dzonegit.subprocess.run')
def test_get_head_failure_non_initialized(mock_run):
    """
    Test case where git is not initialized (or HEAD is missing), causing subprocess failure.
    """
    # Setup the mock to simulate a failed git call (e.g., return code 128)
    mock_run.return_value = mock_subprocess_run(returncode=128)

    # Execute the function
    result = get_head(empty=False)

    # Assertions
    # If subprocess fails, the function should fall back to the initial commit hash
    assert result == INITIAL_COMMIT_HASH
    mock_run.assert_called_once()


@patch('dzonegit.subprocess.run')
def test_get_head_explicitly_empty(mock_run):
    """
    Test case where the 'empty' flag is explicitly set to True.
    The subprocess call should be skipped.
    """
    # Execute the function
    result = get_head(empty=True)

    # Assertions
    # The result must be the initial hash, and the subprocess call must not have happened
    assert result == INITIAL_COMMIT_HASH
    mock_run.assert_not_called()


@patch('dzonegit.subprocess.run')
def test_get_head_default_behavior_fallback(mock_run):
    """
    Test case where the default execution path (no 'empty' arg provided) leads to a failure.
    """
    # Setup the mock to simulate a failed git call
    mock_run.return_value = mock_subprocess_run(returncode=1)

    # Execute the function
    result = get_head() # Uses default empty=False, which then fails

    # Assertions
    # The result should fall back to the initial commit hash
    assert result == INITIAL_COMMIT_HASH
    mock_run.assert_called_once()
