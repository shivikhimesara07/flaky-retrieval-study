import pytest
import subprocess
from unittest.mock import Mock
from pathlib import Path
import dzonegit
from dzonegit import get_head

# The git_dir fixture is reused from the existing test suite
@pytest.fixture(scope="session")
def git_dir(tmpdir_factory):
    d = tmpdir_factory.getbasetemp()
    d.chdir()
    subprocess.call(["git", "init"])
    subprocess.call(["git", "config", "user.name", "dzonegit pytest"])
    subprocess.call(["git", "config", "user.email", "nonexistent@example.com"])
    return d

DEFAULT_EMPTY_HASH = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
SUCCESS_HASH = "a1b2c3d4e5f67890a1b2c3d4e5f67890"

def test_get_head_initial_empty_repo(git_dir):
    # Test case: Initialized repository with no commits
    # This should always return the fallback hash.
    assert get_head() == DEFAULT_EMPTY_HASH
    assert get_head(empty=True) == DEFAULT_EMPTY_HASH

def test_get_head_success_commit_exists(git_dir, mocker):
    # Setup: Create a committed state
    git_dir.chdir()
    git_dir.join("dummy").write("dummy\n")
    subprocess.call(["git", "add", "dummy"])
    subprocess.call(["git", "commit", "-m", "dummy"])

    # Mock subprocess.run to return a specific hash
    mock_result = Mock()
    mock_result.returncode = 0
    mock_result.stdout = f"{SUCCESS_HASH}\n".encode("ascii")
    
    mocker.patch("subprocess.run", return_value=mock_result)

    # Test
    actual_hash = get_head()
    assert actual_hash == SUCCESS_HASH

def test_get_head_subprocess_failure(git_dir, mocker):
    # Test case: Git command fails (e.g., HEAD is detached or invalid)
    mock_result = Mock()
    mock_result.returncode = 128  # Non-zero return code
    mock_result.stdout = b""
    
    mocker.patch("subprocess.run", return_value=mock_result)

    # When subprocess fails, it should fall back to the empty hash
    actual_hash = get_head()
    assert actual_hash == DEFAULT_EMPTY_HASH

def test_get_head_with_empty_flag_true(git_dir, mocker):
    # Test case: The `empty=True` flag forces the fallback hash, regardless of repo state.
    
    # 1. Mock subprocess to simulate success (to ensure it's ignored)
    mock_result = Mock()
    mock_result.returncode = 0
    mock_result.stdout = f"{SUCCESS_HASH}\n".encode("ascii")
    mocker.patch("subprocess.run", return_value=mock_result)
    
    # 2. Call with empty=True
    actual_hash = get_head(empty=True)
    
    # Assert that the expected hash is returned
    assert actual_hash == DEFAULT_EMPTY_HASH
    
    # Assert that subprocess.run was NOT called
    subprocess.run.assert_not_called()
