import os
import pytest
import fs
from fs.fs import rename
# Assuming the project structure provides a mechanism to set up temporary files/dirs
from .setup import *


def test_rename_success():
    """Test successful renaming of a file."""
    old_path = os.path.join(TEST_DIR, "source_file.txt")
    new_path = os.path.join(TEST_DIR, "renamed_file.txt")

    # Setup: Ensure source file exists
    with open(old_path, 'w') as f:
        f.write("test content")

    # Action
    rename(old_path, new_path)

    # Assertions
    assert os.path.exists(new_path) is True
    assert os.path.exists(old_path) is False


def test_rename_source_not_found():
    """Test failure when the source file does not exist."""
    non_existent_old_path = os.path.join(TEST_DIR, "does_not_exist.txt")
    new_path = os.path.join(TEST_DIR, "dummy.txt")

    # We expect os.rename to raise FileNotFoundError (or OSError depending on OS/Python version)
    with pytest.raises(FileNotFoundError):
        rename(non_existent_old_path, new_path)


def test_rename_destination_exists():
    """Test renaming a file to a location where a file already exists (overwrite behavior)."""
    source_file = os.path.join(TEST_DIR, "source_to_overwrite.txt")
    target_file = os.path.join(TEST_DIR, "target_file.txt")

    # Setup 1: Create the target file first
    with open(target_file, 'w') as f:
        f.write("original content")

    # Setup 2: Create the source file
    with open(source_file, 'w') as f:
        f.write("new content")

    # Action: Rename source to target (overwriting target)
    try:
        rename(source_file, target_file)
    except OSError as e:
        # On some systems (like older Windows), rename might fail if the target is open
        pytest.fail(f"Rename failed unexpectedly: {e}")

    # Assertions: Target file still exists, and the source is gone
    assert os.path.exists(target_file) is True
    assert os.path.exists(source_file) is False


def test_rename_self():
    """Test renaming a file to its own path (should succeed)."""
    file_path = os.path.join(TEST_DIR, "self_rename.txt")

    # Setup
    with open(file_path, 'w') as f:
        f.write("test")

    # Action
    rename(file_path, file_path)

    # Assertions
    assert os.path.exists(file_path) is True


def test_rename_with_kwargs():
    """Test that rename handles extra keyword arguments (even if os.rename ignores them)."""
    old_path = os.path.join(TEST_DIR, "source_kwargs.txt")
    new_path = os.path.join(TEST_DIR, "target_kwargs.txt")

    # Setup
    with open(old_path, 'w') as f:
        f.write("data")

    # Action: Pass dummy kwargs
    rename(old_path, new_path, special_flag=True, debug=False)

    # Assertions
    assert os.path.exists(new_path) is True
    assert os.path.exists(old_path) is False
