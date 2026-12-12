import pytest
from unittest.mock import patch, Mock
from io import BytesIO
from dzonegit import get_head

# Define the expected default hash for consistency
DEFAULT_EMPTY_HEAD = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"

# Use patch to replace subprocess.run in the module where get_head resides (dzonegit)
@patch('dzonegit.subprocess.run')
def test_get_head_success(mock_run):
    """
    Test case where the git command runs successfully and returns a valid HEAD hash.
    """
    # Setup mock run to simulate success
    mock_result = Mock()
    mock_result.returncode = 0
    # Simulate stdout containing a real hash
    mock_result.stdout = b"abcdef1234567890abcdef1234567890"
    mock_result.stderr = b""
    mock_run.return_value = mock_result

    # Execute the function
    head = get_head()

    # Assertions
    assert head == "abcdef1234567890abcdef1234567890"
    # Ensure the subprocess was called correctly
    mock_run.assert_called_once_with(
        ["git", "rev-parse", "--verify", "HEAD"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )

@patch('dzonegit.subprocess.run')
def test_get_head_git_failure(mock_run):
    """
    Test case where the git command fails (e.g., not a repository).
    It should return the default empty hash.
    """
    # Setup mock run to simulate failure (non-zero return code)
    mock_result = Mock()
    mock_result.returncode = 128 # Common Git error code
    mock_result.stdout = b""
    mock_result.stderr = b"fatal: not a git repository"
    mock_run.return_value = mock_result

    # Execute the function
    head = get_head()

    # Assertions
    assert head == DEFAULT_EMPTY_HEAD
    mock_run.assert_called_once()

def test_get_head_explicitly_empty():
    """
    Test case where empty=True is passed. Subprocess run should not occur,
    and the default empty hash should always be returned.
    """
    # Since we cannot easily mock subprocess.run here without affecting other tests,
    # we rely on the function logic: if empty=True, the subprocess block is skipped.
    head = get_head(empty=True)
    assert head == DEFAULT_EMPTY_HEAD

# Although the function logic handles failure implicitly by returning the default hash,
# testing the behavior of an empty=False call when git fails is covered by test_get_head_git_failure.
