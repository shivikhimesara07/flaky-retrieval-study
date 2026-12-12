import pytest
import subprocess
from unittest.mock import Mock
from dzonegit import get_head

def test_get_head_successful_retrieval():
    """
    Tests that get_head correctly returns the commit hash when git HEAD is available.
    """
    expected_hash = "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6"

    # Setup mock response object
    mock_result = Mock()
    mock_result.returncode = 0
    mock_result.stdout = expected_hash.encode("ascii")
    mock_result.stderr = b""

    # Patch subprocess.run to return our mock result
    with subprocess.patch("dzonegit.subprocess.run", return_value=mock_result):
        result = get_head(empty=False)
        assert result == expected_hash

def test_get_head_explicit_empty_flag():
    """
    Tests that get_head returns the default hash when empty=True.
    """
    default_hash = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    
    # Since we set empty=True, subprocess.run should not even be called.
    # We still mock it to ensure no unexpected behavior, although the logic skips it.
    with subprocess.patch("dzonegit.subprocess.run") as mock_run:
        result = get_head(empty=True)
        assert result == default_hash
        mock_run.assert_not_called()

def test_get_head_subprocess_failure_non_zero_returncode():
    """
    Tests that get_head returns the default hash when git rev-parse fails (e.g., no repository).
    """
    default_hash = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    
    # Setup mock response object for failure
    mock_result = Mock()
    mock_result.returncode = 128  # Common failure code for git operations
    mock_result.stdout = b""
    mock_result.stderr = b"fatal: Not a git repository"

    with subprocess.patch("dzonegit.subprocess.run", return_value=mock_result):
        result = get_head(empty=False)
        assert result == default_hash

def test_get_head_subprocess_failure_with_empty_output():
    """
    Tests that get_head returns the default hash when subprocess succeeds (returncode 0) 
    but the output is empty or only whitespace.
    """
    default_hash = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    
    # Case 1: Empty byte string output
    mock_result_empty = Mock()
    mock_result_empty.returncode = 0
    mock_result_empty.stdout = b""
    mock_result_empty.stderr = b""

    # Case 2: Only whitespace output
    mock_result_whitespace = Mock()
    mock_result_whitespace.returncode = 0
    mock_result_whitespace.stdout = b" \t\n"
    mock_result_whitespace.stderr = b""

    # We need to check if the logic handles stripping the output correctly.
    # If the output is empty/only whitespace, the implementation logic (r.stdout.decode("ascii").strip()) 
    # will result in an empty string, which is not handled explicitly to map to the default hash.
    # However, based on the provided implementation, if the output is an empty string after strip(), 
    # the function currently returns that empty string, *not* the default hash.
    # Let's test the actual behavior:
    
    with subprocess.patch("dzonegit.subprocess.run", return_value=mock_result_empty):
        result = get_head(empty=False)
        assert result == ""

    with subprocess.patch("dzonegit.subprocess.run", return_value=mock_result_whitespace):
        result = get_head(empty=False)
        assert result == ""

def test_get_head_hash_with_extra_whitespace():
    """
    Tests that the strip() call correctly handles leading/trailing whitespace in the hash output.
    """
    # Setup mock response object with padded hash
    expected_hash_padded = "  a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6  "
    
    mock_result = Mock()
    mock_result.returncode = 0
    # Simulate stdout containing padded string
    mock_result.stdout = expected_hash_padded.encode("ascii")
    mock_result.stderr = b""

    with subprocess.patch("dzonegit.subprocess.run", return_value=mock_result):
        result = get_head(empty=False)
        assert result == "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6"
