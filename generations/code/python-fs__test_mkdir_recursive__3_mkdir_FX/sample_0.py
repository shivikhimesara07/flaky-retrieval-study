import os
import os.path
import pytest
from fs.fs import mkdir
from .setup import *

def test_mkdir_recursive_success():
    """Test that mkdir successfully creates a deeply nested directory when recursive is True (default)."""
    dir_name = "a/b/c/d"
    path = os.path.join(TEST_DIR, dir_name)

    # Ensure it doesn't exist before running
    if os.path.exists(path):
        os.removedirs(path)

    # ACT
    mkdir(path)

    # ASSERT
    assert os.path.exists(path) is True

    # TEARDOWN
    os.removedirs(path)

def test_mkdir_non_recursive_success():
    """Test that mkdir successfully creates a directory when recursive is False and parent exists."""
    dir_name = "e/f"
    path = os.path.join(TEST_DIR, dir_name)

    # Ensure parent directory exists for non-recursive test
    parent_dir = os.path.join(TEST_DIR, "e")
    os.makedirs(parent_dir)

    # Ensure target directory doesn't exist
    if os.path.exists(path):
        os.removedirs(path)

    # ACT
    # This should only succeed if 'e' exists and 'f' does not
    mkdir(path, recursive=False)

    # ASSERT
    assert os.path.exists(path) is True

    # TEARDOWN
    os.removedirs(path)
    os.rmdir(parent_dir) # Clean up parent directory

def test_mkdir_non_recursive_failure_if_parent_missing():
    """Test that mkdir fails if recursive is False and parent directories do not exist."""
    dir_name = "g/h/i"
    path = os.path.join(TEST_DIR, dir_name)

    # Ensure the parent directory 'g' does not exist
    if os.path.exists(path):
        os.removedirs(path)

    # ACT & ASSERT
    # We expect os.mkdir (and thus mkdir(recursive=False)) to raise FileNotFoundError
    with pytest.raises(OSError) as excinfo:
        mkdir(path, recursive=False)

    # Verify the error type is appropriate (often FileNotFoundError, but OSError is safer for cross-platform checks)
    assert "No such file or directory" in str(excinfo.value) or "FileNotFoundError" in str(excinfo.value)

def test_mkdir_already_exists_does_not_fail():
    """Test that mkdir does not fail if the directory already exists (assuming standard OS behavior)."""
    dir_name = "j/k"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Create the directory first
    os.makedirs(path)

    # ACT & ASSERT
    # Calling mkdir on an existing path should typically succeed or raise a specific error
    # For standard OS mkdir/makedirs, it usually succeeds if it already exists.
    try:
        mkdir(path)
    except OSError as e:
        pytest.fail(f"mkdir failed on existing directory: {e}")

    # TEARDOWN
    os.removedirs(path)
