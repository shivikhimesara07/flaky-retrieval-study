import pytest
import subprocess
import os
from pathlib import Path
from dzonegit import get_head

# Reusing the fixture from the project structure
@pytest.fixture(scope="session")
def git_dir(tmpdir_factory):
    d = tmpdir_factory.getbasetemp()
    d.chdir()
    # Initialize git repo
    subprocess.call(["git", "init"], cwd=d)
    # Set up user info
    subprocess.call(["git", "config", "user.name", "dzonegit pytest"], cwd=d)
    subprocess.call(["git", "config", "user.email", "nonexistent@example.com"], cwd=d)
    return d

def test_get_head_initial_empty_state(git_dir):
    """
    Tests that in a newly initialized (empty) repository, get_head returns the initial commit hash.
    """
    git_dir.chdir()
    # In an empty repo, git rev-parse HEAD fails, so it should return the default hash.
    assert get_head() == "4b825dc642cb6eb9a060e54bf8d69288fbee4904"

def test_get_head_populating_repository(git_dir):
    """
    Tests that after adding a commit, get_head returns the actual commit SHA.
    """
    git_dir.chdir()
    
    # 1. Initial state check (should be empty hash)
    assert get_head() == "4b825dc642cb6eb9a060e54bf8d69288fbee4904"

    # 2. Make a commit
    dummy_file = git_dir / "dummy"
    dummy_file.write_text("dummy content\n")
    subprocess.call(["git", "add", str(dummy_file)], cwd=git_dir)
    subprocess.call(["git", "commit", "-m", "Initial commit"], cwd=git_dir)

    # 3. Check the resulting HEAD
    actual_head = get_head()
    
    # The HEAD should no longer be the empty hash
    assert actual_head != "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    
    # Ensure the returned hash is a valid SHA length (40 characters)
    assert len(actual_head) == 40

def test_get_head_with_empty_flag(git_dir):
    """
    Tests that passing empty=True always returns the default initial commit hash,
    even if the repository is populated.
    """
    git_dir.chdir()
    
    # 1. Populate the repo
    dummy_file = git_dir / "dummy"
    dummy_file.write_text("dummy content\n")
    subprocess.call(["git", "add", str(dummy_file)], cwd=git_dir)
    subprocess.call(["git", "commit", "-m", "Commit 1"], cwd=git_dir)

    # 2. Get head forcing the empty return
    assert get_head(empty=True) == "4b825dc642cb6eb9a060e54bf8d69288fbee4904"

def test_get_head_outside_git_repo():
    """
    Tests behavior when the script is run in a directory that is not a Git repository.
    The git command should fail, resulting in the default hash.
    """
    # Create a temporary directory that is NOT a git repository
    temp_dir = Path("./test_outside_repo")
    temp_dir.mkdir(exist_ok=True)
    
    try:
        # Run get_head in the non-git directory
        result = get_head()
        # Since the subprocess call will fail, it should return the default
        assert result == "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    finally:
        # Clean up
        subprocess.run(["rm", "-rf", str(temp_dir)])
