import pytest
import subprocess
from unittest.mock import MagicMock, patch
import dzonegit
import os
import tempfile
from pathlib import Path

# We use a standard fixture setup similar to the example, but we will heavily rely on mocking
# to control the subprocess behavior.

@pytest.fixture
def mock_subprocess_run():
    """Fixture to patch subprocess.run globally for tests."""
    with patch('dzonegit.subprocess.run') as mock_run:
        yield mock_run

def test_get_head_empty_repository_default_case(mock_subprocess_run):
    """
    Test case where git rev-parse fails (e.g., not a git repo),
    forcing the function to return the default initial commit hash.
    """
    # Setup mock to simulate failure (non-zero return code)
    mock_run = MagicMock()
    mock_run.returncode = 1
    mock_subprocess_run.return_value = mock_run

    # Execution
    result = dzonegit.get_head()

    # Assertions
    assert result == "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    # Ensure subprocess.run was called
    mock_subprocess_run.assert_called_once()

def test_get_head_empty_repository_initial_commit_path(mock_subprocess_run):
    """
    Test case where git rev-parse fails, specifically hitting the initial commit path.
    This simulates a completely fresh repository setup.
    """
    # Setup mock to simulate failure (non-zero return code)
    mock_run = MagicMock()
    mock_run.returncode = 1
    mock_subprocess_run.return_value = mock_run

    # Execution
    result = dzonegit.get_head(empty=True)

    # Assertions
    assert result == "4b825dc642cb6eb9a060e54bf8d69288fbee4904"

def test_get_head_successful_commit(mock_subprocess_run):
    """
    Test case where git rev-parse succeeds and returns a valid commit hash.
    """
    expected_hash = "a1b2c3d4e5f67890abcdef0123456789abcdef"
    
    # Setup mock to simulate success
    mock_run = MagicMock()
    mock_run.returncode = 0
    # We need to simulate the stdout bytes object
    mock_run.stdout = expected_hash.encode("ascii") 
    mock_subprocess_run.return_value = mock_run

    # Execution
    result = dzonegit.get_head()

    # Assertions
    assert result == expected_hash
    mock_subprocess_run.assert_called_once()


def test_get_head_successful_commit_with_whitespace(mock_subprocess_run):
    """
    Test case where git rev-parse succeeds but the output contains leading/trailing whitespace,
    which should be stripped by the function.
    """
    expected_hash = "c0ffee00112233445566778899aabbcc"
    
    # Setup mock to simulate success with whitespace
    mock_run = MagicMock()
    mock_run.returncode = 0
    # Output with extra spaces
    mock_run.stdout = f" {expected_hash}  ".encode("ascii") 
    mock_subprocess_run.return_value = mock_run

    # Execution
    result = dzonegit.get_head()

    # Assertions
    assert result == expected_hash

def test_get_head_mocking_behavior_when_git_is_not_found(mock_subprocess_run):
    """
    Test case simulating an environment where the 'git' executable cannot be found.
    subprocess.run will typically raise FileNotFoundError, but we must ensure the
    mock setup handles this failure path gracefully (or let the underlying mock handle it).
    Since the provided code doesn't explicitly handle OSError/FileNotFoundError,
    we rely on the mock returning a failure state (returncode != 0) to match the function's logic.
    """
    # Setup mock to simulate failure (returncode 1)
    mock_run = MagicMock()
    mock_run.returncode = 1
    mock_subprocess_run.return_value = mock_run

    # Execution
    result = dzonegit.get_head()

    # Assertions
    # Since the return code is 1, the function skips the return path and returns the default
    assert result == "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
