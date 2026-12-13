import pytest
import subprocess
from unittest.mock import patch, Mock
from io import BytesIO
from dzonegit import get_head

# The default hash returned when Git operation fails or empty=True
EMPTY_HEAD_HASH = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"

def test_get_head_empty_flag_forces_empty_hash():
    """
    Test that when the empty flag is set, the function immediately returns the
    specific empty commit hash, regardless of the Git state.
    """
    # We don't need to mock subprocess here because the function should short-circuit
    assert get_head(empty=True) == EMPTY_HEAD_HASH

def test_get_head_success_returns_sha_from_subprocess(mocker):
    """
    Test case where 'git rev-parse --verify HEAD' successfully returns a SHA.
    """
    expected_sha = "a1b2c3d4e5f67890abcdef0123456789"

    # Set up the mock subprocess.run to simulate success
    mock_result = Mock()
    mock_result.returncode = 0
    # Simulate the output being the SHA
    mock_result.stdout = expected_sha.encode("ascii")
    mock_result.stderr = b""

    # Patch subprocess.run globally
    with patch('subprocess.run', return_value=mock_result):
        result = get_head()
        # The function should return the stripped SHA
        assert result == expected_sha

def test_get_head_success_returns_head_reference_from_subprocess(mocker):
    """
    Test case where 'git rev-parse --verify HEAD' successfully returns 'HEAD' (not a SHA).
    """
    expected_ref = "HEAD"

    # Set up the mock subprocess.run to simulate success
    mock_result = Mock()
    mock_result.returncode = 0
    # Simulate the output being 'HEAD'
    mock_result.stdout = expected_ref.encode("ascii")
    mock_result.stderr = b""

    # Patch subprocess.run globally
    with patch('subprocess.run', return_value=mock_result):
        result = get_head()
        # The function should return the reference string
        assert result == expected_ref

def test_get_head_subprocess_failure_falls_back_to_empty_hash(mocker):
    """
    Test case where 'git rev-parse --verify HEAD' fails (e.g., not in a git repo).
    The function should fall back to returning the empty hash.
    """
    # Set up the mock subprocess.run to simulate failure (non-zero return code)
    mock_result = Mock()
    mock_result.returncode = 1
    mock_result.stdout = b""
    mock_result.stderr = b"fatal: not a git repository"

    # Patch subprocess.run globally
    with patch('subprocess.run', return_value=mock_result):
        result = get_head()
        # The function should fall back to the default empty hash
        assert result == EMPTY_HEAD_HASH

def test_get_head_subprocess_io_error_falls_back_to_empty_hash(mocker):
    """
    Test case where subprocess.run raises an exception (e.g., git not found).
    The function should handle this gracefully and fall back to the empty hash.
    """
    # Configure the mock to raise a CalledProcessError
    with patch('subprocess.run', side_effect=subprocess.CalledProcessError(1, 'git')):
        result = get_head()
        # The function should fall back to the default empty hash
        assert result == EMPTY_HEAD_HASH
