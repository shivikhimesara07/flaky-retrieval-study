import pytest
import subprocess
from unittest.mock import Mock, patch
import dzonegit

def mock_subprocess_run(returncode, stdout_bytes=b'', stderr_bytes=b''):
    """Helper function to create a mock subprocess.CompletedProcess object."""
    mock_process = Mock()
    mock_process.returncode = returncode
    mock_process.stdout = stdout_bytes
    mock_process.stderr = stderr_bytes
    return mock_process

@patch('dzonegit.subprocess.run')
def test_get_head_success(mock_subprocess_run):
    """Test case where 'git rev-parse HEAD' successfully returns a SHA."""
    expected_sha = "a1b2c3d4e5f67890abcdef"
    
    # Set the mock to return a successful process object
    mock_subprocess_run.return_value = mock_subprocess_run(
        returncode=0, 
        stdout_bytes=expected_sha.encode('ascii')
    )
    
    result = dzonegit.get_head()
    assert result == expected_sha
    
    # Verify that the subprocess was called correctly
    mock_subprocess_run.assert_called_once()
    
@patch('dzonegit.subprocess.run')
def test_get_head_failure_non_zero_returncode(mock_subprocess_run):
    """Test case where 'git rev-parse HEAD' fails (e.g., no HEAD reference)."""
    
    # Set the mock to return a failed process object
    mock_subprocess_run.return_value = mock_subprocess_run(
        returncode=128, 
        stdout_bytes=b'', 
        stderr_bytes=b'error'
    )
    
    # The function should fall through and return the initial commit SHA
    expected_fallback = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    result = dzonegit.get_head()
    
    assert result == expected_fallback
    mock_subprocess_run.assert_called_once()

@patch('dzonegit.subprocess.run')
def test_get_head_failure_empty_flag(mock_subprocess_run):
    """Test case where empty=True is passed, bypassing subprocess execution."""
    expected_fallback = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    
    result = dzonegit.get_head(empty=True)
    
    assert result == expected_fallback
    
    # Verify that the subprocess was never called
    mock_subprocess_run.assert_not_called()


@patch('dzonegit.subprocess.run')
def test_get_head_handling_whitespace(mock_subprocess_run):
    """Test case where the subprocess output contains trailing whitespace."""
    expected_sha_with_space = "a1b2c3d4e5f67890abcdef   "
    
    # Set the mock to return a successful process object with whitespace
    mock_subprocess_run.return_value = mock_subprocess_run(
        returncode=0, 
        stdout_bytes=expected_sha_with_space.encode('ascii')
    )
    
    # The function should strip the whitespace
    result = dzonegit.get_head()
    
    assert result == "a1b2c3d4e5f67890abcdef"
    mock_subprocess_run.assert_called_once()

@patch('dzonegit.subprocess.run')
def test_get_head_initial_commit_fallback_direct(mock_subprocess_run):
    """Test that the default fallback is returned when no arguments are provided 
    and the Git command is mocked to fail."""
    
    # Setup the mock to fail (non-zero return code)
    mock_subprocess_run.return_value = mock_subprocess_run(
        returncode=1, 
        stdout_bytes=b'', 
        stderr_bytes=b''
    )
    
    expected_fallback = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    
    result = dzonegit.get_head()
    
    assert result == expected_fallback
    mock_subprocess_run.assert_called_once()
