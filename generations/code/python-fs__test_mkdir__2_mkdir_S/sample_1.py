import os
import pytest
import fs
from pathlib import Path
import tempfile # Needed if we decide to mock OS behavior, but tmp_path handles most of it

# Helper function to get the module under test
def mkdir(path, recursive=True, **kwargs):
    """Unix equivalent *mkdir*"""
    import os
    if recursive:
        os.makedirs(path, **kwargs)
    else:
        os.mkdir(path, **kwargs)

def test_mkdir_non_recursive_success(tmp_path: Path):
    """Tests successful creation of a single directory."""
    test_dir = tmp_path / "single_dir"
    
    # Ensure it doesn't exist initially
    assert not test_dir.exists()

    # Act
    mkdir(test_dir, recursive=False)

    # Assert
    assert test_dir.is_dir()

def test_mkdir_recursive_success(tmp_path: Path):
    """Tests successful creation of a deeply nested directory structure."""
    # The target path is a subdirectory deep within tmp_path
    test_dir = tmp_path / "level1" / "level2" / "level3"
    
    # Ensure the structure doesn't exist initially
    assert not test_dir.exists()

    # Act
    mkdir(test_dir, recursive=True)

    # Assert
    assert test_dir.is_dir()
    
    # Check intermediate directories were created
    intermediate_dir = tmp_path / "level1" / "level2"
    assert intermediate_dir.is_dir()

def test_mkdir_non_recursive_already_exists_failure(tmp_path: Path):
    """Tests that calling mkdir (non-recursive) fails if the directory already exists."""
    test_dir = tmp_path / "existing_dir"
    
    # Setup: Create the directory first
    os.makedirs(test_dir)
    
    # Assert pre-condition
    assert test_dir.is_dir()

    # Check that FileExistsError is raised
    with pytest.raises(FileExistsError):
        mkdir(test_dir, recursive=False)

def test_mkdir_non_recursive_parent_missing_failure(tmp_path: Path):
    """Tests that calling mkdir (non-recursive) fails if a parent directory is missing."""
    # We try to create 'a/b' when 'a' does not exist
    missing_parent_dir = tmp_path / "missing_parent" / "child"
    
    # Ensure the parent directory structure is absent
    assert not (tmp_path / "missing_parent").exists()

    # Check that FileNotFoundError is raised
    with pytest.raises(FileNotFoundError):
        mkdir(missing_parent_dir, recursive=False)

def test_mkdir_recursive_handles_existing_path(tmp_path: Path):
    """Tests that mkdir (recursive) does not fail if the path already exists."""
    test_dir = tmp_path / "pre_existing_dir"
    
    # Setup: Create the directory first
    os.makedirs(test_dir)
    
    # Ensure it exists
    assert test_dir.is_dir()

    # Act (should not raise an error, and should remain a directory)
    try:
        mkdir(test_dir, recursive=True)
    except Exception as e:
        pytest.fail(f"mkdir (recursive) failed unexpectedly on existing directory: {e}")
    
    # Assert
    assert test_dir.is_dir()

def test_mkdir_empty_path_failure(tmp_path: Path):
    """Tests that mkdir fails if the path is an empty string."""
    
    # Check that the underlying os function raises ValueError or similar
    # os.makedirs('') raises NotADirectoryError on some systems, but often it's just
    # an invalid path name. Let's check the standard behavior of os.mkdir/os.makedirs.
    
    # On Unix, os.mkdir('') raises ValueError
    with pytest.raises(ValueError):
        mkdir("", recursive=False)
        
    # It should also fail for recursive
    with pytest.raises(ValueError):
        mkdir("", recursive=True)
