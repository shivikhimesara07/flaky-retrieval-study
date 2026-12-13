import os
import pytest
import fs.fs

def test_mkdir_recursive_success(tmp_path):
    """Test successful creation of a nested directory using the default recursive behavior."""
    target_dir = tmp_path / "a/b/c"
    
    # Should succeed without issues
    fs.mkdir(target_dir)
    
    assert os.path.isdir(target_dir)

def test_mkdir_non_recursive_success(tmp_path):
    """Test successful creation of a single directory (non-recursive)."""
    target_dir = tmp_path / "single_dir"
    
    # Explicitly call non-recursive mode
    fs.mkdir(target_dir, recursive=False)
    
    assert os.path.isdir(target_dir)

def test_mkdir_already_exists(tmp_path):
    """Test that calling mkdir on an existing directory raises FileExistsError."""
    target_dir = tmp_path / "existing_dir"
    
    # Ensure it exists first
    os.makedirs(target_dir)
    
    # Test recursive call
    with pytest.raises(FileExistsError):
        fs.mkdir(target_dir, recursive=True)
        
    # Test non-recursive call
    with pytest.raises(FileExistsError):
        fs.mkdir(target_dir, recursive=False)

def test_mkdir_non_recursive_parent_missing(tmp_path):
    """Test that calling mkdir on a directory where parent does not exist raises FileExistsError (or equivalent OS error)."""
    
    # Create a target dir path where the parent (e.g., 'nonexistent') does not exist
    target_dir = tmp_path / "nonexistent_parent/target"
    
    # Since os.mkdir fails if the parent doesn't exist, we expect the underlying OS exception
    # which translates to FileExistsError or similar on some systems, but typically OSError
    # for non-existent path during a non-recursive call.
    with pytest.raises(OSError):
        fs.mkdir(target_dir, recursive=False)

def test_mkdir_recursive_parent_missing_success(tmp_path):
    """Test that mkdir successfully creates the directory even if parent directories do not exist (recursive=True)."""
    
    # Create a path structure that does not exist yet
    target_dir = tmp_path / "deep/nested/new"
    
    # This should succeed because of the recursive flag
    fs.mkdir(target_dir)
    
    assert os.path.isdir(target_dir)
