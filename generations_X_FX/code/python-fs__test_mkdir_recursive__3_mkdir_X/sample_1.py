import os.path
import pytest
import fs
from fs.fs import mkdir
from .setup import *

# --- Test Cases for Recursive Creation (Default) ---

def test_mkdir_recursive_success():
    """Tests successful creation of a deeply nested directory using recursive=True (default)."""
    dir_name = "foo/bar/baz"
    path = os.path.join(TEST_DIR, dir_name)

    # Ensure it doesn't exist before testing
    if (os.path.exists(path)):
        os.removedirs(path)

    mkdir(path)

    assert os.path.isdir(path) is True
    
    # Cleanup
    os.removedirs(path)


def test_mkdir_recursive_success_with_kwargs():
    """Tests successful creation with extra kwargs (e.g., mode)."""
    dir_name = "foo/bar/baz"
    path = os.path.join(TEST_DIR, dir_name)

    if (os.path.exists(path)):
        os.removedirs(path)

    # Use mode=0o755
    mkdir(path, mode=0o755) 

    assert os.path.isdir(path) is True

    # Cleanup
    os.removedirs(path)


# --- Test Cases for Non-Recursive Creation ---

def test_mkdir_non_recursive_success():
    """Tests successful creation when the parent directory already exists."""
    parent_dir = "foo"
    dir_name = "bar"
    path = os.path.join(TEST_DIR, parent_dir, dir_name)

    # Setup: Ensure parent exists
    parent_path = os.path.join(TEST_DIR, parent_dir)
    os.makedirs(parent_path) 

    # Ensure target doesn't exist
    if (os.path.exists(path)):
        os.removedirs(path)

    # Test: Create the final directory (non-recursive)
    mkdir(path, recursive=False)

    assert os.path.isdir(path) is True
    
    # Cleanup
    os.removedirs(parent_path)


def test_mkdir_non_recursive_failure_parent_missing():
    """Tests failure when attempting non-recursive creation and the parent path does not exist."""
    dir_name = "bar"
    path = os.path.join(TEST_DIR, "missing_parent", dir_name)

    # Ensure parent directory does not exist
    if os.path.exists(os.path.join(TEST_DIR, "missing_parent")):
        os.removedirs(os.path.join(TEST_DIR, "missing_parent"))

    # Assert that calling mkdir with recursive=False raises a FileExistsError or similar OS error
    # Depending on the OS/Python version, this might be OSError, but FileExistsError is common for mkdir failures
    with pytest.raises((OSError, FileExistsError)):
        mkdir(path, recursive=False)


# --- Test Cases for Existing Directory Handling ---

def test_mkdir_recursive_existing_directory():
    """Tests that mkdir succeeds silently if the directory already exists (recursive=True)."""
    dir_name = "foo/bar"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Create the directory first
    mkdir(path) 

    # Test: Call mkdir again (should not raise an error)
    try:
        mkdir(path)
    except Exception as e:
        pytest.fail(f"mkdir failed on existing directory: {e}")

    # Cleanup
    os.removedirs(path)


def test_mkdir_non_recursive_existing_directory_failure():
    """Tests that mkdir fails if the directory already exists (recursive=False)."""
    dir_name = "foo"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Create the directory first
    mkdir(path) 

    # Test: Call mkdir again with recursive=False (should raise an error)
    with pytest.raises((OSError, FileExistsError)):
        mkdir(path, recursive=False)

    # Cleanup
    os.removedirs(path)
