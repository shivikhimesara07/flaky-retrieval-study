import os
import pytest
import shutil
from fs.fs import mkdir

# Helper to check if a path is a directory
def is_dir(path):
    return os.path.isdir(path)

def test_mkdir_successful_recursive(tmp_path):
    """Test successful creation of a nested directory structure."""
    nested_dir = tmp_path / "a" / "b" / "c"
    
    # Act
    mkdir(nested_dir, recursive=True)

    # Assert
    assert is_dir(nested_dir)
    assert os.path.exists(nested_dir)

def test_mkdir_successful_non_recursive(tmp_path):
    """Test successful creation of a single directory."""
    single_dir = tmp_path / "single"
    
    # Act
    mkdir(single_dir, recursive=False)

    # Assert
    assert is_dir(single_dir)
    assert os.path.exists(single_dir)

def test_mkdir_fails_if_already_exists(tmp_path):
    """Test that mkdir raises FileExistsError if the directory already exists."""
    existing_dir = tmp_path / "existing"
    os.makedirs(existing_dir)  # Ensure it exists

    # Test recursive case
    with pytest.raises(FileExistsError):
        mkdir(existing_dir, recursive=True)
    
    # Test non-recursive case
    with pytest.raises(FileExistsError):
        mkdir(existing_dir, recursive=False)

def test_mkdir_fails_if_parent_does_not_exist_non_recursive(tmp_path):
    """Test that non-recursive mkdir fails if the parent path component is missing."""
    # We create 'parent' but not 'parent/child'
    parent_dir = tmp_path / "parent"
    os.makedirs(parent_dir)
    
    # Attempt to create 'parent/child' non-recursively
    child_path = parent_dir / "child"

    # Act & Assert
    with pytest.raises(FileNotFoundError):
        mkdir(child_path, recursive=False)

def test_mkdir_success_creates_nested_structure_recursively(tmp_path):
    """Ensure mkdir creates the full path if recursive=True and parents don't exist."""
    # We ensure no part of the path exists initially
    nested_path = tmp_path / "level1" / "level2" / "level3"

    # Act
    mkdir(nested_path, recursive=True)

    # Assert
    assert os.path.exists(nested_path)
