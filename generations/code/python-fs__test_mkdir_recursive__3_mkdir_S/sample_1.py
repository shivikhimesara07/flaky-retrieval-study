import os
import pytest
from fs.fs import mkdir

def test_mkdir_success_non_recursive(tmp_path):
    """Test that mkdir successfully creates a single directory."""
    test_dir = tmp_path / "single_dir"
    
    # Use mkdir without recursive=True
    mkdir(test_dir, recursive=False)
    
    assert os.path.isdir(test_dir)

def test_mkdir_success_recursive(tmp_path):
    """Test that mkdir successfully creates nested directories."""
    # Create a deep path: base/level1/level2/target
    deep_dir = tmp_path / "deep" / "level1" / "level2" / "target"
    
    # Use mkdir with recursive=True (the default)
    mkdir(deep_dir, recursive=True)
    
    assert os.path.isdir(deep_dir)
    # Check intermediate directories exist
    assert os.path.isdir(tmp_path / "deep" / "level1")
    assert os.path.isdir(tmp_path / "deep" / "level1" / "level2")

def test_mkdir_already_exists_raises_fileexistserror(tmp_path):
    """Test that attempting to create an existing directory raises FileExistsError."""
    test_dir = tmp_path / "existing_dir"
    
    # Pre-create the directory
    os.makedirs(test_dir)
    
    # The function should fail if the target already exists
    with pytest.raises(FileExistsError):
        mkdir(test_dir, recursive=False)

def test_mkdir_path_is_a_file(tmp_path):
    """Test that mkdir fails if the target path already exists as a file."""
    file_path = tmp_path / "existing_file.txt"
    # Pre-create the file
    with open(file_path, "w") as f:
        f.write("test")
    
    # Attempt to create it as a directory
    with pytest.raises(IsADirectoryError):
        # Note: os.mkdir raises IsADirectoryError if the path exists but is a file
        mkdir(file_path, recursive=False)

def test_mkdir_non_existent_parent_raises_on_non_recursive(tmp_path):
    """
    Test that non-recursive mkdir fails if the parent directory does not exist.
    
    We create a path 'A/B' where 'A' does not exist.
    """
    # tmp_path is the root. We want to create 'missing_parent/target'
    target_dir = tmp_path / "missing_parent" / "target"
    
    # Ensure the parent 'missing_parent' does not exist
    missing_parent = tmp_path / "missing_parent"
    assert not os.path.exists(missing_parent)
    
    # Non-recursive mkdir requires the parent to exist, so this should fail.
    with pytest.raises(FileNotFoundError):
        mkdir(target_dir, recursive=False)

def test_mkdir_handles_empty_path_if_supported(tmp_path):
    """
    Test the behavior of mkdir when given an empty path. 
    (Typically, this would fail on most systems, but testing the wrapper behavior).
    """
    # On most systems, os.mkdir('') or os.makedirs('') fails. 
    # We assert the expected failure (FileNotFoundError is common for this).
    empty_path = ""
    
    # Using recursive=True (os.makedirs)
    with pytest.raises(NotADirectoryError):
        mkdir(empty_path, recursive=True)
