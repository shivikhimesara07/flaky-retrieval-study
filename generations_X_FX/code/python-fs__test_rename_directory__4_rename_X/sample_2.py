import os.path
import pytest
import fs
from fs.fs import rename
from .setup import *
import shutil

# --- Helper functions for test setup/teardown ---

def create_file(path, content="test data"):
    """Creates a simple file for testing."""
    with open(os.path.join(TEST_DIR, path), 'w') as f:
        f.write(content)

def create_directory(path):
    """Creates a simple directory for testing."""
    os.makedirs(os.path.join(TEST_DIR, path), exist_ok=True)

# --- Test Cases ---

def test_rename_file_success():
    """Tests successful renaming of a file."""
    old_file = "file_to_rename.txt"
    new_file = "renamed_file.txt"
    old_path = os.path.join(TEST_DIR, old_file)
    new_path = os.path.join(TEST_DIR, new_file)

    # Setup: Create the original file
    create_file(old_file)
    assert os.path.exists(old_path) is True
    assert os.path.exists(new_path) is False

    # Action: Rename the file
    try:
        rename(old_path, new_path)
    except Exception as e:
        pytest.fail(f"Rename failed unexpectedly: {e}")

    # Assertions
    assert os.path.exists(old_path) is False
    assert os.path.exists(new_path) is True

    # Cleanup
    os.remove(new_path)


def test_rename_directory_success():
    """Tests successful renaming of a directory."""
    old_dir = "old_directory"
    new_dir = "new_directory"
    old_path = os.path.join(TEST_DIR, old_dir)
    new_path = os.path.join(TEST_DIR, new_dir)

    # Setup: Create the original directory
    create_directory(old_dir)
    assert os.path.isdir(old_path) is True
    assert os.path.isdir(new_path) is False

    # Action: Rename the directory
    try:
        rename(old_path, new_path)
    except Exception as e:
        pytest.fail(f"Rename failed unexpectedly: {e}")

    # Assertions
    assert os.path.isdir(old_path) is False
    assert os.path.isdir(new_path) is True

    # Cleanup
    shutil.rmtree(new_path)


def test_rename_source_not_found():
    """Tests that renaming fails if the source path does not exist."""
    old_path = os.path.join(TEST_DIR, "non_existent_file.txt")
    new_path = os.path.join(TEST_DIR, "target.txt")

    # Action & Assertion: os.rename typically raises FileNotFoundError (or OSError on older Python/OS)
    # We expect the underlying OS function to raise an exception.
    with pytest.raises((FileNotFoundError, OSError)):
        rename(old_path, new_path)

def test_rename_target_exists_and_is_a_directory():
    """
    Tests renaming a file onto an existing directory.
    On POSIX systems, this usually fails or replaces, but we test the expected failure
    when the target is a directory and the source is a file.
    """
    old_file = "file_to_rename.txt"
    new_dir = "existing_directory"
    old_path = os.path.join(TEST_DIR, old_file)
    new_path = os.path.join(TEST_DIR, new_dir)

    # Setup: Create the source file and the target directory
    create_file(old_file)
    create_directory(new_dir)
    assert os.path.exists(old_path) is True
    assert os.path.isdir(new_path) is True

    # Action & Assertion: Renaming a file onto a directory usually raises OSError
    with pytest.raises(OSError):
        rename(old_path, new_path)
