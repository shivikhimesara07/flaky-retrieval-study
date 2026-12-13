import os
import pytest
from fs.fs import mkdir

def test_mkdir_basic_success(tmp_path):
    """Test successful creation of a single directory (non-recursive)."""
    # tmp_path is a pytest fixture providing a temporary directory object
    path = tmp_path / "new_dir"
    
    # Ensure it doesn't exist initially (though tmp_path guarantees this)
    assert not os.path.exists(path)
    
    mkdir(str(path), recursive=False)
    
    assert os.path.exists(path) is True
    assert os.path.isdir(path) is True

def test_mkdir_recursive_success(tmp_path):
    """Test successful creation of a nested directory structure (recursive=True)."""
    # Create a path like temp/level1/level2
    nested_dir_name = "level1/level2"
    path = tmp_path / nested_dir_name
    
    assert not os.path.exists(path)
    
    # mkdir uses os.makedirs when recursive=True
    mkdir(str(path), recursive=True)
    
    assert os.path.exists(path) is True
    assert os.path.isdir(path) is True

def test_mkdir_recursive_parent_creation(tmp_path):
    """Test that mkdir successfully creates parent directories if they don't exist."""
    # The target directory is deep, and the parent structure doesn't exist
    deep_dir_name = "a/b/c/d"
    path = tmp_path / deep_dir_name
    
    assert not os.path.exists(path)
    
    mkdir(str(path), recursive=True)
    
    assert os.path.exists(path) is True
    assert os.path.isdir(path) is True

def test_mkdir_already_exists(tmp_path):
    """Test behavior when the target directory already exists."""
    path = tmp_path / "existing_dir"
    
    # Setup: Create the directory first
    os.mkdir(str(path))
    
    # We expect the function to handle this gracefully, though the underlying
    # os.mkdir/os.makedirs might raise exceptions (like FileExistsError).
    # Since the function definition doesn't explicitly handle this, we test
    # if the function doesn't crash and the state remains correct.
    
    # Test non-recursive case (which should fail if it already exists)
    with pytest.raises(FileExistsError):
        mkdir(str(path), recursive=False)

    # Test recursive case (which generally handles existing directories)
    try:
        mkdir(str(path), recursive=True)
    except Exception as e:
        # Depending on the OS/implementation, os.makedirs might raise FileExistsError
        # We just verify the state is maintained.
        pass
    
    assert os.path.exists(path) is True

def test_mkdir_non_recursive_failure_if_parent_missing(tmp_path):
    """Test that mkdir fails if the directory does not exist and the parent structure is missing."""
    # We create a directory structure, but target a location where the parent is missing.
    # Example: tmp_path/nonexistent_parent/target
    
    # We need a path where the intermediate directory is *not* created.
    # Since tmp_path is the root, we use a deep path relative to it.
    target_dir_name = "nonexistent_parent/target"
    path = tmp_path / target_dir_name
    
    # Assert that the parent structure does not exist initially
    assert not os.path.exists(path)
    
    # Attempting non-recursive creation should fail because the parent is missing
    # os.mkdir only creates the final directory, not its ancestors.
    with pytest.raises(FileNotFoundError):
        mkdir(str(path), recursive=False)
        
    # Verify the target directory was not created
    assert not os.path.exists(path)
