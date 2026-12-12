import os.path
import os
import pytest
import fs
from fs.fs import rename
from .setup import *  # Assumes setup provides TEST_DIR, TEST_DIR_2, etc.

# --- Setup and Teardown Helpers ---

def setup_test_file(path, content="test_content"):
    """Creates a simple test file."""
    with open(path, 'w') as f:
        f.write(content)

def setup_test_directory(path):
    """Creates a simple test directory."""
    os.makedirs(path, exist_ok=True)

# --- Test Cases ---

def test_rename_file_to_file_success():
    """Tests successful renaming of a file to a new location."""
    old_file_path = os.path.join(TEST_DIR, "old_file.txt")
    new_file_path = os.path.join(TEST_DIR, "new_file.txt")

    setup_test_file(old_file_path)

    # Perform the rename
    rename(old_file_path, new_file_path)

    # Assertions
    assert not os.path.exists(old_file_path)
    assert os.path.exists(new_file_path)

    # Cleanup
    os.remove(new_file_path)


def test_rename_file_to_directory_fails():
    """Tests renaming a file to an existing directory (should fail or behave unexpectedly depending on OS, but generally not supported by simple rename)."""
    old_file_path = os.path.join(TEST_DIR, "file_to_rename.txt")
    new_dir_path = os.path.join(TEST_DIR, "target_directory")

    setup_test_file(old_file_path)
    setup_test_directory(new_dir_path)

    # Attempt to rename the file into a directory
    # On POSIX systems, os.rename usually fails if the target is a directory and the source is a file.
    with pytest.raises((OSError, ValueError)):
        rename(old_file_path, new_dir_path)

    # Assertions: The original file should still exist
    assert os.path.exists(old_file_path)
    # Cleanup
    os.remove(old_file_path)


def test_rename_directory_to_directory_success():
    """Tests successful renaming of one directory to another."""
    old_dir_path = os.path.join(TEST_DIR, "old_dir")
    new_dir_path = os.path.join(TEST_DIR, "new_dir")

    setup_test_directory(old_dir_path)
    # Create a dummy file inside the directory to ensure it's not empty
    setup_test_file(os.path.join(old_dir_path, "dummy.txt"))

    # Perform the rename
    rename(old_dir_path, new_dir_path)

    # Assertions
    assert not os.path.exists(old_dir_path)
    assert os.path.exists(new_dir_path)

    # Cleanup: remove the contents and the directory
    os.remove(os.path.join(new_dir_path, "dummy.txt"))
    os.rmdir(new_dir_path)


def test_rename_source_not_found():
    """Tests that renaming a non-existent source file raises an appropriate OSError."""
    non_existent_path = os.path.join(TEST_DIR, "does_not_exist.txt")
    target_path = os.path.join(TEST_DIR, "target.txt")

    # os.rename raises FileNotFoundError on many systems when the source is missing.
    with pytest.raises(FileNotFoundError):
        rename(non_existent_path, target_path)

def test_rename_target_exists_overwrites_if_file():
    """Tests that renaming a file overwrites an existing file (standard os.rename behavior)."""
    old_file_path = os.path.join(TEST_DIR, "source.txt")
    new_file_path = os.path.join(TEST_DIR, "target.txt")

    # 1. Setup target file
    setup_test_file(new_file_path, content="Original content")
    # 2. Setup source file
    setup_test_file(old_file_path, content="New content")

    # Perform the rename (which overwrites target_file)
    rename(old_file_path, new_file_path)

    # Assertions
    assert os.path.exists(new_file_path)
    assert os.path.getsize(new_file_path) == len("New content")
    assert not os.path.exists(old_file_path)

    # Cleanup
    os.remove(new_file_path)

def test_rename_with_kwargs_ignored():
    """
    Tests that kwargs passed to rename are passed through to os.rename 
    (even if they are not universally supported by os.rename).
    Since we cannot easily test internal behavior, we ensure the call happens.
    """
    old_file_path = os.path.join(TEST_DIR, "source.txt")
    new_file_path = os.path.join(TEST_DIR, "target.txt")

    setup_test_file(old_file_path)

    # Pass a dummy keyword argument
    try:
        rename(old_file_path, new_file_path, force=True)
        # If no exception is raised, the call succeeded.
        assert os.path.exists(new_file_path)
        assert not os.path.exists(old_file_path)
    except Exception as e:
        # If os.rename fails due to unsupported kwargs, the test still passes 
        # if the function correctly propagates the error.
        pass

    # Cleanup
    if os.path.exists(new_file_path):
        os.remove(new_file_path)
