import os
import pytest
import shutil
from fs.fs import mkdir

# The function under test relies on the underlying os module,
# and the tests use tmp_path for temporary file system operations.

@pytest.fixture
def setup_and_teardown(tmp_path):
    """Fixture to ensure cleanup happens after tests."""
    yield tmp_path
    # Cleanup is handled automatically by tmp_path, but this pattern is useful
    # if we were modifying non-temporary paths.

def test_mkdir_basic_non_recursive_success(tmp_path):
    """Test successful creation of a single directory (non-recursive)."""
    new_dir = tmp_path / "single_dir"
    
    # Test case 1: Non-recursive
    mkdir(str(new_dir), recursive=False)
    
    assert os.path.isdir(new_dir)

def test_mkdir_basic_recursive_success(tmp_path):
    """Test successful creation of a nested directory structure (recursive)."""
    nested_dir = tmp_path / "level1" / "level2" / "target"
    
    # Test case 1: Recursive
    mkdir(str(nested_dir), recursive=True)
    
    assert os.path.isdir(nested_dir)

def test_mkdir_non_recursive_fails_if_parent_missing(tmp_path):
    """Test that mkdir(..., recursive=False) fails if any parent directory doesn't exist."""
    # We are trying to create 'missing_parent/target' but only 'missing_parent' exists
    # (and we haven't created it yet).
    
    target_dir = tmp_path / "missing_parent" / "target"
    
    # Ensure the parent 'missing_parent' does not exist
    assert not os.path.exists(target_dir.parent) 

    with pytest.raises(FileExistsError):
        # os.mkdir will fail because the path components are not all created
        # (In standard Python, os.mkdir requires the full path to be available)
        # Note: The underlying implementation uses os.mkdir which raises FileExistsError 
        # if the path is partially created but not fully available, 
        # or if a component exists and is not a directory.
        mkdir(str(target_dir), recursive=False)


def test_mkdir_fails_if_directory_already_exists(tmp_path):
    """Test that calling mkdir on an existing directory raises FileExistsError."""
    existing_dir = tmp_path / "existing_dir"
    os.makedirs(existing_dir)
    
    with pytest.raises(FileExistsError):
        # Whether recursive or not, the OS call will fail if the directory exists.
        mkdir(str(existing_dir), recursive=True)

def test_mkdir_non_recursive_raises_file_exists_error(tmp_path):
    """Explicitly test the non-recursive failure path."""
    existing_dir = tmp_path / "existing_dir"
    os.makedirs(existing_dir)

    # We expect the behavior of os.mkdir
    with pytest.raises(FileExistsError):
        mkdir(str(existing_dir), recursive=False)

def test_mkdir_recursive_handles_complex_path(tmp_path):
    """Test creation with a long, complex path structure."""
    complex_path = tmp_path / "a" / "b" / "c" / "d" / "e"
    
    mkdir(str(complex_path), recursive=True)
    
    assert os.path.isdir(complex_path)

# Note on kwargs: Since the provided function definition does not show how
# `**kwargs` are utilized beyond being passed to `os.makedirs`/`os.mkdir`,
# we cannot rigorously test specific attributes (like mode) without mocking 
# the OS functions. We assume the underlying OS functions handle them correctly.
