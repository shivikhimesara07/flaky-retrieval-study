import os
import pytest
import fs
from fs.fs import mkdir
from .setup import *

# --- Test Cases for mkdir ---

def test_mkdir_basic_creation():
    """Tests successful creation of a non-recursive directory."""
    dir_name = "foo_basic"
    path = os.path.join(TEST_DIR, dir_name)

    if os.path.exists(path):
        raise ValueError("Directory %s already exists!" % path)

    mkdir(path, recursive=False)

    assert os.path.exists(path) is True
    # Cleanup
    os.rmdir(path)

def test_mkdir_recursive_creation():
    """Tests successful creation of a directory structure using recursive=True (default)."""
    dir_name = "foo_recursive/bar"
    path = os.path.join(TEST_DIR, dir_name)

    if os.path.exists(path):
        raise ValueError("Directory %s already exists!" % path)

    # This requires os.makedirs functionality
    mkdir(path)

    assert os.path.exists(path) is True
    # Cleanup (must use rmtree for nested directories)
    import shutil
    shutil.rmtree(os.path.join(TEST_DIR, "foo_recursive"))

def test_mkdir_with_recursive_false_failure():
    """Tests that mkdir fails when recursive=False and parent directories do not exist."""
    non_existent_parent = "non_existent_parent/child"
    path = os.path.join(TEST_DIR, non_existent_parent)

    if os.path.exists(path):
        raise ValueError("Directory %s already exists!" % path)

    # Standard os.mkdir will raise FileNotFoundError if parent doesn't exist
    with pytest.raises(FileNotFoundError):
        mkdir(path, recursive=False)

def test_mkdir_already_exists_non_recursive_raises_error():
    """Tests that mkdir raises an error if the directory already exists when recursive=False."""
    dir_name = "foo_exists"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Create the directory first
    os.mkdir(path)

    # Test: Try to create it again without recursion
    with pytest.raises(FileExistsError):
        mkdir(path, recursive=False)

    # Cleanup
    os.rmdir(path)

def test_mkdir_already_exists_recursive_raises_error():
    """Tests that mkdir raises an error if the directory already exists (even with recursive=True)."""
    dir_name = "foo_exists_r"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Create the directory first
    os.mkdir(path)

    # Test: Try to create it again
    with pytest.raises(FileExistsError):
        mkdir(path, recursive=True)

    # Cleanup
    os.rmdir(path)
