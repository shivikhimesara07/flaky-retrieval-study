import pytest
import subprocess
import os
from io import StringIO
from pathlib import Path

# Import the function under test
from dzonegit import get_head

@pytest.fixture(scope="session")
def git_dir(tmpdir_factory):
    """
    Creates a temporary directory and initializes it as a git repository.
    """
    d = tmpdir_factory.getbasetemp()
    d.chdir()
    
    # Initialize git repository
    subprocess.call(["git", "init"])
    
    # Set user config (required for commits)
    subprocess.call(["git", "config", "user.name", "dzonegit pytest"])
    subprocess.call(["git", "config", "user.email", "nonexistent@example.com"])
    
    return d

def test_get_head_in_empty_repository(git_dir):
    """
    Tests that get_head returns the default SHA when the repository has no commits.
    """
    git_dir.chdir()
    # The initial state is uncommitted, so get_head should return the default.
    default_sha = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    assert get_head() == default_sha

def test_get_head_after_commit(git_dir):
    """
    Tests that get_head returns the correct SHA after at least one commit.
    """
    git_dir.chdir()
    
    # 1. Make an initial commit
    commit_path = git_dir / "test_file.txt"
    commit_path.write_text("initial content\n")
    subprocess.call(["git", "add", "test_file.txt"])
    subprocess.call(["git", "commit", "-m", "Initial commit"])
    
    # 2. Get the head after the commit
    head_sha = get_head()
    
    # 3. Check that the SHA is different from the default (meaning a commit happened)
    default_sha = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    assert head_sha != default_sha
    
    # Optional: Verify it looks like a valid SHA (40 hex chars)
    assert len(head_sha) == 40
    
def test_get_head_explicit_empty(git_dir):
    """
    Tests that get_head returns the default SHA when the empty flag is explicitly set.
    """
    git_dir.chdir()
    default_sha = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    
    # Even if commits exist, setting empty=True should enforce the default return value
    # Note: This relies on the implementation detail that the function short-circuits
    # before the git command runs.
    
    # To fully test this, we must assume the underlying code behavior.
    # Since we cannot easily force a commit and then bypass the git check, we test the path.
    result = get_head(empty=True)
    assert result == default_sha
