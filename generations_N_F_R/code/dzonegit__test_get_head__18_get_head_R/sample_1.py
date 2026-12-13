import pytest
import subprocess
from io import StringIO, BytesIO
from pathlib import Path
import dzonegit

@pytest.fixture(scope="session")
def git_dir(tmpdir_factory):
    """Fixture to create a basic git repository."""
    d = tmpdir_factory.getbasetemp()
    d.chdir()
    # Initialize a bare repository
    subprocess.call(["git", "init"])
    subprocess.call(["git", "config", "user.name", "dzonegit pytest"])
    subprocess.call(["git", "config", "user.email", "nonexistent@example.com"])
    return d

def test_get_head_empty_repository(git_dir):
    """
    Test that get_head returns the default empty hash if no commits exist.
    """
    git_dir.chdir()
    # The repository is initialized but has no commits yet.
    expected_empty_hash = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    actual_hash = dzonegit.get_head()
    assert actual_hash == expected_empty_hash

def test_get_head_initialized_repository(git_dir):
    """
    Test that get_head returns a real hash after commits have been made.
    """
    git_dir.chdir()
    
    # 1. Initial commit (moves out of the 'empty' state)
    git_dir.join("initial.txt").write("test content")
    subprocess.call(["git", "add", "initial.txt"])
    subprocess.call(["git", "commit", "-m", "Initial commit"])

    # 2. Check the hash
    actual_hash = dzonegit.get_head()

    # It should no longer be the default empty hash
    assert actual_hash != "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    # It should be a standard SHA length (40 characters)
    assert len(actual_hash) == 40

def test_get_head_with_empty_flag(git_dir):
    """
    Test that providing empty=True bypasses git and returns the default hash,
    even if the repository is fully initialized.
    """
    git_dir.chdir()
    
    # Ensure the repo is definitely initialized (by adding a commit)
    git_dir.join("file.txt").write("data")
    subprocess.call(["git", "add", "file.txt"])
    subprocess.call(["git", "commit", "-m", "setup"])
    
    # Call get_head with the empty flag
    expected_hash = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    actual_hash = dzonegit.get_head(empty=True)
    
    assert actual_hash == expected_hash
