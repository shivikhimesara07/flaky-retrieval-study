import os
import pytest
import tempfile
from fs.fs import mkdir

@pytest.mark.parametrize("recursive, expected_success", [
    (True, True),   # Test recursive success
    (False, True),  # Test non-recursive success
])
def test_mkdir_basic_success(tmp_path, recursive, expected_success):
    """Tests successful creation of a directory."""
    
    # We use tmp_path to ensure the test is isolated
    dir_name = "test_dir"
    path = tmp_path / dir_name
    
    # Call mkdir
    mkdir(str(path), recursive=recursive)
    
    # Check if the directory was created
    assert os.path.exists(path) is True

def test_mkdir_recursive_success(tmp_path):
    """Tests successful creation of a deeply nested directory structure."""
    
    dir_name = "foo/bar/baz"
    path = tmp_path / dir_name
    
    # Call mkdir, which should create all necessary parent directories
    mkdir(str(path), recursive=True)
    
    # Check the final path and intermediate parents
    assert os.path.exists(path) is True
    assert os.path.exists(tmp_path / "foo" / "bar") is True

def test_mkdir_non_recursive_success(tmp_path):
    """Tests successful creation of a single level directory."""
    
    dir_name = "foo"
    path = tmp_path / dir_name
    
    # Call mkdir with recursive=False
    mkdir(str(path), recursive=False)
    
    # Check the directory exists
    assert os.path.exists(path) is True

def test_mkdir_non_recursive_failure_parent_missing(tmp_path):
    """
    Tests that mkdir fails with FileNotFoundError if the parent directory does not exist 
    when recursive=False.
    """
    # Create a temporary directory structure that does NOT contain the required parent
    # We use a temporary parent path that does not exist
    non_existent_parent = tmp_path / "nonexistent_parent"
    
    # The target directory is nested inside the non_existent_parent
    dir_name = "target_dir"
    path = non_existent_parent / dir_name
    
    # Ensure the parent does not exist
    assert not os.path.exists(non_existent_parent)

    # We expect FileNotFoundError because os.mkdir cannot create the parent
    with pytest.raises(FileNotFoundError):
        mkdir(str(path), recursive=False)

def test_mkdir_already_exists_behavior(tmp_path):
    """
    Tests behavior when the directory already exists. 
    Note: Both os.mkdir and os.makedirs will raise FileExistsError 
    if the target exists and they cannot handle it (e.g., if the path 
    is a file). If the directory exists, the function should ideally 
    not re-create it, and should not raise an error if it's a directory.
    We test the specific behavior of os.makedirs (used when recursive=True).
    """
    dir_name = "existing_dir"
    path = tmp_path / dir_name
    
    # 1. Ensure it exists
    os.makedirs(path)

    # 2. Test recursive=True case
    # os.makedirs will raise FileExistsError if the directory already exists.
    # We assert this behavior, as this is the standard Python behavior.
    with pytest.raises(FileExistsError):
        mkdir(str(path), recursive=True)
