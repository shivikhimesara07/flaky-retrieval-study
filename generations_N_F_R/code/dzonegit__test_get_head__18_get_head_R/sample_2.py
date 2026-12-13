import pytest
import subprocess
from unittest.mock import Mock, patch
import dzonegit

# Since the original function uses subprocess, we must patch it.

def test_get_head_empty_repo_no_commit():
    """
    Test case where the repository has been initialized but no commits exist.
    The git command should fail (return code != 0), causing get_head to return 
    the designated empty commit hash.
    """
    # Setup the mock subprocess result object (representing failure)
    mock_result_failure = Mock()
    mock_result_failure.returncode = 1
    
    # Patch subprocess.run globally for this test
    with patch('dzonegit.subprocess.run', return_value=mock_result_failure) as mock_run:
        # Call the function
        result = dzonegit.get_head()
        
        # Assertions
        assert result == "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
        # Ensure git was actually called
        mock_run.assert_called_once()

def test_get_head_populated_repo_successful_call():
    """
    Test case where the repository has commits.
    The git command should succeed (return code 0), and the function should return 
    the SHA provided by git.
    """
    expected_sha = "a1b2c3d4e5f67890abcdef1234567890"

    # Setup the mock subprocess result object (representing success)
    mock_result_success = Mock()
    mock_result_success.returncode = 0
    # Mock stdout to return the expected SHA bytes
    mock_result_success.stdout = expected_sha.encode("ascii")
    
    # Patch subprocess.run
    with patch('dzonegit.subprocess.run', return_value=mock_result_success) as mock_run:
        # Call the function
        result = dzonegit.get_head()
        
        # Assertions
        assert result == expected_sha
        mock_run.assert_called_once()

def test_get_head_empty_flag_explicitly():
    """
    Test case where the 'empty' flag is explicitly set to True.
    The git command should not be run, and the default empty commit hash should be returned.
    """
    default_empty_sha = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    
    # We must ensure subprocess.run is NOT called
    with patch('dzonegit.subprocess.run') as mock_run:
        # Call the function with empty=True
        result = dzonegit.get_head(empty=True)
        
        # Assertions
        assert result == default_empty_sha
        # Verify that subprocess.run was never called
        mock_run.assert_not_called()

def test_get_head_empty_flag_and_successful_git_call():
    """
    Test case where the 'empty' flag is True, but the git command still succeeds.
    The function must prioritize the empty=True argument and return the default SHA.
    """
    default_empty_sha = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    
    # Setup a successful mock result (to prove we ignore it)
    mock_result_success = Mock()
    mock_result_success.returncode = 0
    mock_result_success.stdout = "SOME_OTHER_SHA".encode("ascii")
    
    with patch('dzonegit.subprocess.run', return_value=mock_result_success) as mock_run:
        # Call the function with empty=True
        result = dzonegit.get_head(empty=True)
        
        # Assertions
        assert result == default_empty_sha
        # Verify that the git command was still called, but the result was overridden
        # (This behavior is implicit in the function logic: if not empty, run git.
        # If empty is True, the git check is skipped, and the function returns early.
        # Let's refine the test to confirm the call is skipped, which is the intended behavior.)
        mock_run.assert_not_called()
