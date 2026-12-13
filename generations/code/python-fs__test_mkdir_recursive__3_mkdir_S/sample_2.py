import pytest
import os
import fs
from fs.fs import mkdir

def test_mkdir_recursive_success_deep_path(tmp_path):
    """Tests successful creation of a deep directory structure using recursive=True."""
    root = tmp_path
    deep_path = os.path.join(root, "a", "b", "c")

    # Use mkdir(recursive=True)
    mkdir(deep_path, recursive=True)

    assert os.path.exists(deep_path)
    # Verify the intermediate directories exist
    assert os.path.exists(os.path.join(root, "a"))
    assert os.path.exists(os.path.join(root, "a", "b"))

def test_mkdir_recursive_success_shallow_path(tmp_path):
    """Tests successful creation of a shallow directory using recursive=True."""
    root = tmp_path
    shallow_path = os.path.join(root, "d")

    mkdir(shallow_path, recursive=True)

    assert os.path.islink(shallow_path) is False # Ensure it's a directory
    assert os.path.exists(shallow_path)

def test_mkdir_non_recursive_success(tmp_path):
    """Tests successful creation of a single directory using recursive=False."""
    root = tmp_path
    single_path = os.path.join(root, "single")

    mkdir(single_path, recursive=False)

    assert os.path.exists(single_path)

def test_mkdir_non_recursive_failure_parent_does_not_exist(tmp_path):
    """Tests failure when trying to create a subdirectory without the parent existing (recursive=False)."""
    root = tmp_path
    # We create 'a' but not 'a/b'
    parent_path = os.path.join(root, "a")
    os.makedirs(parent_path) # Manually create the parent
    
    # Try to create 'a/b' without 'a' being guaranteed to exist (we are testing the failure case)
    # We need a path where the parent is missing relative to the root
    missing_parent_path = os.path.join(root, "missing", "b")

    with pytest.raises(FileNotFoundError):
        mkdir(missing_parent_path, recursive=False)

def test_mkdir_failure_already_exists(tmp_path):
    """Tests failure when attempting to create a directory that already exists."""
    root = tmp_path
    existing_path = os.path.join(root, "existing")
    
    # Setup: ensure the directory exists
    os.makedirs(existing_path)

    # Test 1: Non-recursive failure
    with pytest.raises(FileExistsError):
        mkdir(existing_path, recursive=False)

    # Test 2: Recursive failure (should also fail if it already exists)
    with pytest.raises(FileExistsError):
        mkdir(existing_path, recursive=True)

def test_mkdir_edge_case_root_directory(tmp_path):
    """Tests creating a directory at the root level of the temporary path."""
    root = tmp_path
    new_dir_name = "test_root_dir"
    new_dir_path = os.path.join(root, new_dir_name)

    # We don't use recursive here, as the parent (root) always exists
    mkdir(new_dir_path, recursive=False)

    assert os.path.exists(new_dir_path)
