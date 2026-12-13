import pytest
import subprocess
import os
from pathlib import Path
import dzonegit

# Replicate the fixture structure provided in the project
@pytest.fixture(scope="session")
def git_dir(tmpdir_factory):
    """Sets up a temporary, initialized Git repository."""
    d = tmpdir_factory.getbasetemp()
    d.chdir()
    subprocess.call(["git", "init"])
    subprocess.call(["git", "config", "user.name", "dzonegit pytest"])
    subprocess.call(["git", "config", "user.email", "nonexistent@example.com"])
    return d

EMPTY_TREE_SHA = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"

def test_get_head_empty_repo(git_dir):
    """Test that an uncommitted, initialized repo returns the empty tree SHA."""
    git_dir.chdir()
    # The repository is initialized but has no commits
    assert dzonegit.get_head() == EMPTY_TREE_SHA

def test_get_head_with_commits(git_dir):
    """Test that a repo with commits returns the actual HEAD SHA, not the empty tree SHA."""
    git_dir.chdir()

    # Create a commit
    git_dir.join("dummy").write("dummy\n")
    subprocess.call(["git", "add", "dummy"])
    subprocess.call(["git", "commit", "-m", "dummy"])

    # Get the actual commit hash
    expected_sha = subprocess.check_output(
        ["git", "rev-parse", "HEAD"]
    ).decode("ascii").strip()

    # Test get_head() returns the real SHA
    result = dzonegit.get_head()
    assert result == expected_sha
    assert result != EMPTY_TREE_SHA

def test_get_head_empty_flag(git_dir):
    """Test that passing empty=True always returns the empty tree SHA, regardless of repo state."""
    git_dir.chdir()

    # First, ensure the repo is committed
    git_dir.join("dummy").write("dummy\n")
    subprocess.call(["git", "add", "dummy"])
    subprocess.call(["git", "commit", "-m", "dummy"])

    # Now test with empty=True
    assert dzonegit.get_head(empty=True) == EMPTY_TREE_SHA

def test_get_head_not_a_git_repo():
    """Test that if the directory is not a git repo, the function falls back to the empty tree SHA."""
    # Create a temporary directory that is not git initialized
    temp_dir = Path("temp_not_git")
    temp_dir.mkdir()
    temp_dir.chdir()

    try:
        # Calling get_head() from a non-repo directory should fail git commands
        # and thus fall back to the default SHA.
        assert dzonegit.get_head() == EMPTY_TREE_SHA
    finally:
        # Clean up the temporary directory
        os.chdir("..")
        subprocess.run(["rm", "-rf", "temp_not_git"])
