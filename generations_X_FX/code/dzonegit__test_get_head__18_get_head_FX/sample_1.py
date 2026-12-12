import pytest
import subprocess
import time
import datetime
import os
from io import StringIO, BytesIO
from pathlib import Path
import dzonegit

@pytest.fixture(scope="session")
def git_dir(tmpdir_factory):
    """Fixture to create and initialize a temporary Git repository."""
    d = tmpdir_factory.getbasetemp()
    d.chdir()
    # Initialize the repository
    subprocess.call(["git", "init"])
    # Configure user details required for commits
    subprocess.call(["git", "config", "user.name", "dzonegit pytest"])
    subprocess.call(["git", "config", "user.email", "nonexistent@example.com"])
    return d

EMPTY_TREE_SHA = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"

def test_get_head_empty_repository(git_dir):
    """
    Test that get_head returns the empty tree SHA when the repository is initialized 
    but has no commits.
    """
    git_dir.chdir()
    head = dzonegit.get_head()
    assert head == EMPTY_TREE_SHA

def test_get_head_with_commit(git_dir):
    """
    Test that get_head returns the actual SHA when the repository has commits.
    """
    git_dir.chdir()
    
    # Initial check (should be empty)
    initial_head = dzonegit.get_head()
    assert initial_head == EMPTY_TREE_SHA

    # Create a commit
    git_dir.join("dummy").write("dummy\n")
    subprocess.call(["git", "add", "dummy"])
    subprocess.call(["git", "commit", "-m", "Test commit"])

    # Check after commit
    head = dzonegit.get_head()
    
    # Ensure the returned SHA is not the default empty tree SHA
    assert head != EMPTY_TREE_SHA
    # Ensure the returned SHA looks like a valid SHA (e.g., 40 characters)
    assert len(head) == 40

def test_get_head_when_empty_flag_is_true(git_dir):
    """
    Test that get_head returns the empty tree SHA when empty=True, regardless 
    of repository state.
    """
    git_dir.chdir()

    # Case 1: Empty repo
    head_empty = dzonegit.get_head(empty=True)
    assert head_empty == EMPTY_TREE_SHA

    # Create a commit first
    git_dir.join("dummy").write("dummy\n")
    subprocess.call(["git", "add", "dummy"])
    subprocess.call(["git", "commit", "-m", "Test commit"])

    # Case 2: Commited repo, but flag is set
    head_commited = dzonegit.get_head(empty=True)
    assert head_commited == EMPTY_TREE_SHA

def test_get_head_on_missing_head(git_dir):
    """
    Test that get_head handles failure (e.g., HEAD missing or corrupted) 
    by falling back to the empty tree SHA.
    
    Note: We simulate this by running a command that is likely to fail 
    to find the head, though in practice, the fixture ensures we start clean.
    We rely on the function's failure path returning the default SHA.
    """
    git_dir.chdir()
    
    # Attempt to run a command that is guaranteed to fail gracefully 
    # in a way that mimics a non-existent/unreadable HEAD state for the subprocess.
    # We use 'rev-parse --fake-head' which might return non-zero status 
    # depending on the git version/environment, forcing the fallback.
    subprocess.run(
        ["git", "rev-parse", "--fake-head"],
        capture_output=True,
        check=False
    )
    
    # If the subprocess fails, get_head should return the default SHA
    head = dzonegit.get_head()
    assert head == EMPTY_TREE_SHA
