import os
import pytest
import fs.fs

# Note: We assume the test environment provides a temporary directory fixture 
# (like tmp_path) which is standard in pytest.

def test_mkdir_recursive_success(tmp_path):
    """Test that mkdir successfully creates a deep nested directory."""
    # tmp_path is a pytest fixture that provides a temporary directory path
    deep_dir = tmp_path / "a/b/c"
    
    # 1. Check initial state
    assert not deep_dir.is_dir()
    
    # 2. Execute the function
    fs.mkdir(str(deep_dir), recursive=True)
    
    # 3. Assert final state
    assert os.path.isdir(str(deep_dir))
    
    # Check intermediate directories were also created
    assert os.path.isdir(str(deep_dir.parent.parent))

def test_mkdir_non_recursive_success(tmp_path):
    """Test that mkdir successfully creates a single directory."""
    dir_name = "single_dir"
    path = tmp_path / dir_name
    
    # 1. Check initial state
    assert not os.path.exists(str(path))
    
    # 2. Execute the function
    fs.mkdir(str(path), recursive=False)
    
    # 3. Assert final state
    assert os.path.isdir(str(path))

def test_mkdir_non_recursive_failure_parent_missing(tmp_path):
    """
    Test that mkdir fails if a parent directory does not exist 
    when recursive=False.
    """
    # We create the root temp dir, but attempt to create a subdirectory 
    # under a path that does not exist (e.g., 'nonexistent/target')
    
    # Setup: We ensure that 'nonexistent' does not exist within tmp_path
    non_existent_parent = tmp_path / "nonexistent"
    
    target_dir = non_existent_parent / "target"
    
    # Ensure the parent doesn't exist
    assert not os.path.exists(str(non_existent_parent))
    
    # os.mkdir (which is used when recursive=False) will raise FileNotFoundError/OSError 
    # if the parent doesn't exist.
    with pytest.raises((FileNotFoundError, OSError)):
        fs.mkdir(str(target_dir), recursive=False)

def test_mkdir_already_exists_failure(tmp_path):
    """
    Test that mkdir raises an error if the target path already exists.
    This test must be run twice: once for recursive=True, once for recursive=False.
    """
    path = tmp_path / "existing_dir"
    
    # Setup: Create the directory first
    os.makedirs(str(path))
    assert os.path.exists(str(path))

    # Test Case 1: Recursive mode
    with pytest.raises(FileExistsError):
        # Note: os.makedirs raises FileExistsError on Windows/some systems, 
        # or OSError/FileExistsError on others. FileExistsError is the most precise catch.
        fs.mkdir(str(path), recursive=True)

    # Test Case 2: Non-recursive mode
    with pytest.raises(FileExistsError):
        fs.mkdir(str(path), recursive=False)

def test_mkdir_non_existent_path_is_not_created_if_parent_is_missing_and_recursive_is_false(tmp_path):
    """
    Re-test the failure case for clarity: if the full path doesn't exist and
    we are not recursive, we should not create it.
    """
    # We test a path structure that definitely does not exist within tmp_path
    deep_non_existent_path = tmp_path / "nonexistent_level_1" / "nonexistent_level_2"
    
    # Ensure the directory does not exist
    assert not os.path.exists(str(deep_non_existent_path))
    
    # Assert that the expected error is raised
    with pytest.raises(FileNotFoundError):
        fs.mkdir(str(deep_non_existent_path), recursive=False)
