import pytest
import subprocess
from unittest import mock
from dzonegit import get_head

# The hardcoded fallback SHA value
FALLBACK_SHA = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"

@mock.patch("dzonegit.subprocess.run")
def test_get_head_success(mock_run):
    """
    Test case where git rev-parse successfully finds the HEAD SHA.
    """
    expected_sha = "abcdef1234567890"
    
    # Setup the mock to return a successful result
    mock_result = mock.Mock()
    mock_result.returncode = 0
    # Note: stdout must be bytes for subprocess.run
    mock_result.stdout = expected_sha.encode("ascii")
    mock_result.stderr = b""
    mock_run.return_value = mock_result

    result = get_head()
    
    # Assertions
    assert result == expected_sha
    mock_run.assert_called_once()

@mock.patch("dzonegit.subprocess.run")
def test_get_head_failure_fallback(mock_run):
    """
    Test case where git rev-parse fails (e.g., not a git repo).
    The function should fall back to the hardcoded empty SHA.
    """
    # Setup the mock to return a failure
    mock_result = mock.Mock()
    mock_result.returncode = 128 # Common Git error code
    mock_result.stdout = b""
    mock_result.stderr = b"fatal: not a git repository"
    mock_run.return_value = mock_result

    result = get_head()
    
    # Assertions
    assert result == FALLBACK_SHA
    mock_run.assert_called_once()

def test_get_head_explicitly_empty():
    """
    Test case where the 'empty=True' flag is set. 
    The subprocess call should be bypassed, and the fallback SHA should be returned immediately.
    """
    # We cannot patch subprocess here because we are testing the short-circuit path
    # If we were testing the whole module, we'd need to mock the dependency, 
    # but here we just test the logic path.
    result = get_head(empty=True)
    
    assert result == FALLBACK_SHA

# Optional: Test scenario where subprocess succeeds but stdout is empty (should still fail/fallback)
@mock.patch("dzonegit.subprocess.run")
def test_get_head_empty_stdout_fallback(mock_run):
    """
    Test case where subprocess returns 0 but stdout is empty (e.g., corrupted pipe).
    The implementation logic (r.stdout.decode().strip()) should result in an empty string,
    which is implicitly treated as a failure path in the current function design 
    (since the function only checks r.returncode == 0).
    
    NOTE: The provided function does NOT explicitly check if the decoded string is empty.
    It only checks the return code. We test the strict logic: if returncode=0, it returns
    the stripped output, even if empty.
    """
    mock_result = mock.Mock()
    mock_result.returncode = 0
    mock_result.stdout = b""  # Empty bytes
    mock_result.stderr = b""
    mock_run.return_value = mock_result

    # The implementation: r.stdout.decode("ascii").strip() -> ""
    # The function does not have an explicit check for empty string, so it returns the empty string.
    result = get_head()
    
    # Since the test environment is likely not a git repo, we are testing the
    # non-empty path (which should have been mocked away). 
    # If we ran this in a real git repo, this test would fail (as the SHA would not be empty).
    # We rely on the mock setup to ensure the subprocess logic is tested.
    assert result == ""
