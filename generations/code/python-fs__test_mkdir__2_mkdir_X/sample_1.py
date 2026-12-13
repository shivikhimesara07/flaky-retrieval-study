import os.path
import pytest
import fs
import unittest
from .setup import *

# Helper function to ensure cleanup happens even if tests fail
def cleanup_dir(path):
    """Removes a directory if it exists."""
    if os.path.exists(path):
        try:
            # Attempt to remove the directory
            os.rmdir(path)
        except OSError:
            # If rmdir fails (e.g., it's not empty), remove contents recursively
            import shutil
            shutil.rmtree(path)

def test_mkdir_basic_success():
    """Tests successful creation of a single directory (default recursive=True)."""
    dir_name = "basic_dir"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Ensure it doesn't exist
    if os.path.exists(path):
        cleanup_dir(path)

    # Action
    fs.mkdir(path)

    # Assertion
    assert os.path.exists(path) is True
    
    # Teardown
    cleanup_dir(path)

def test_mkdir_non_recursive_success():
    """Tests successful creation of a single directory when recursive=False."""
    dir_name = "non_recursive_dir"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Ensure it doesn't exist
    if os.path.exists(path):
        cleanup_dir(path)

    # Action
    fs.mkdir(path, recursive=False)

    # Assertion
    assert os.path.exists(path) is True
    
    # Teardown
    cleanup_dir(path)

def test_mkdir_recursive_nested_success():
    """Tests successful creation of nested directories (recursive=True)."""
    # Path: TEST_DIR/foo/bar/baz
    dir_name = "foo/bar/baz"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Ensure the path doesn't exist
    if os.path.exists(path):
        cleanup_dir(path)

    # Action
    # This tests os.makedirs behavior
    fs.mkdir(path)

    # Assertion
    assert os.path.exists(path) is True
    
    # Teardown
    cleanup_dir(path)

def test_mkdir_fails_when_directory_already_exists():
    """Tests that mkdir raises an error if the directory already exists."""
    dir_name = "existing_dir"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Create the directory first
    if os.path.exists(path):
        cleanup_dir(path)
    fs.mkdir(path)

    # Action & Assertion: Attempt to create it again
    with pytest.raises(OSError):
        fs.mkdir(path)

    # Teardown: Clean up the existing directory
    cleanup_dir(path)
