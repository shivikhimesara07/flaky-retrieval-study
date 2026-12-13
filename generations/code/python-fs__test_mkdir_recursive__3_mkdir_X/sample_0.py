import os
import pytest
import fs
from fs.fs import mkdir
from .setup import *

def test_mkdir_recursive_success():
    """Test successful creation of a nested directory structure using recursion."""
    dir_name = "test_mkdir_recursive/foo/bar"
    path = os.path.join(TEST_DIR, dir_name)

    # Ensure the path does not exist initially
    if os.path.exists(path):
        os.removedirs(path)

    # Execute the function under test
    mkdir(path, recursive=True)

    # Assert the directory structure was created
    assert os.path.exists(path) is True

    # Cleanup
    os.removedirs(path)


def test_mkdir_non_recursive_success():
    """Test successful creation of a single directory without recursion."""
    dir_name = "test_mkdir_non_recursive"
    path = os.path.join(TEST_DIR, dir_name)

    # Ensure the path does not exist initially
    if os.path.exists(path):
        os.removedirs(path)

    # Execute the function under test
    mkdir(path, recursive=False)

    # Assert the directory was created
    assert os.path.exists(path) is True

    # Cleanup
    os.removedirs(path)


def test_mkdir_non_recursive_already_exists_fails():
    """Test that non-recursive mkdir raises an error if the directory already exists."""
    dir_name = "test_mkdir_non_recursive_exists"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Create the directory manually first
    os.mkdir(path)

    # Assert that calling mkdir non-recursively on an existing directory fails
    with pytest.raises(FileExistsError):
        mkdir(path, recursive=False)

    # Cleanup
    os.removedirs(path)


def test_mkdir_recursive_already_exists_succeeds():
    """Test that recursive mkdir succeeds gracefully if the directory already exists."""
    dir_name = "test_mkdir_recursive_exists/foo"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Create the directory structure manually first
    os.mkdir(os.path.join(TEST_DIR, dir_name, "foo"))

    # Assert that calling mkdir recursively on an existing directory does not fail
    try:
        mkdir(path, recursive=True)
        assert os.path.exists(path) is True
    except FileExistsError:
        pytest.fail("mkdir raised FileExistsError unexpectedly when directory existed.")

    # Cleanup
    os.removedirs(path)
