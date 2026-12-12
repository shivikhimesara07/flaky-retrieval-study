import os.path
import pytest
import fs
import unittest
from .setup import *

def test_mkdir_recursive_success():
    """Test that mkdir creates nested directories successfully when recursive=True (default)."""
    dir_name = "foo/bar/baz"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Ensure path does not exist
    if os.path.exists(path):
        os.removedirs(path)

    # Action
    fs.mkdir(path)

    # Assertion
    assert os.path.exists(path) is True

    # Teardown
    os.removedirs(path)

def test_mkdir_non_recursive_success():
    """Test that mkdir creates a single directory successfully when recursive=False."""
    dir_name = "single_dir"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Ensure path does not exist
    if os.path.exists(path):
        os.removedirs(path)

    # Action
    fs.mkdir(path, recursive=False)

    # Assertion
    assert os.path.exists(path) is True

    # Teardown
    os.removedirs(path)

def test_mkdir_non_recursive_already_exists_fails():
    """Test that mkdir raises FileExistsError if the directory already exists when recursive=False."""
    dir_name = "existing_dir_test"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Create the directory first
    os.mkdir(path)

    # Action & Assertion: Expect an error
    with pytest.raises(FileExistsError):
        fs.mkdir(path, recursive=False)

    # Teardown
    os.removedirs(path)

def test_mkdir_non_existent_parent_recursive_success():
    """Test that mkdir correctly creates the full path including non-existent parents when recursive=True."""
    dir_name = "a/b/c"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Ensure path does not exist
    if os.path.exists(path):
        os.removedirs(path)

    # Action
    fs.mkdir(path, recursive=True)

    # Assertion
    assert os.path.exists(path) is True

    # Teardown
    os.removedirs(path)

def test_mkdir_file_exists_fails():
    """Test that mkdir raises FileExistsError if a file exists at the target path."""
    dir_name = "file_conflict"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Create a file at the target path
    with open(path, 'w') as f:
        f.write("test")

    # Action & Assertion: Expect an error
    with pytest.raises(FileExistsError):
        fs.mkdir(path)

    # Teardown (remove the file)
    os.remove(path)
