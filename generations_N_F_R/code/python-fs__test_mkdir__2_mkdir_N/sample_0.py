import os
import shutil
import pytest
from fs.fs import mkdir

@pytest.mark.parametrize("path, recursive, expected_exists", [
    ("test_dir", False, True),  # Basic non-recursive creation
    ("test_dir/sub_dir", True, True),  # Nested recursive creation
    ("test_dir/sub_dir/sub_sub_dir", True, True),  # Deep recursive creation
])
def test_mkdir_success(tmp_path, path, recursive, expected_exists):
    """Test successful directory creation based on the recursive flag."""
    
    # Use the temp directory path to ensure cleanup
    target_path = tmp_path / path

    # Ensure the directory does not exist initially (for clearer testing)
    if target_path.exists():
        shutil.rmtree(target_path)

    # Execute the function
    mkdir(str(target_path), recursive=recursive)

    # Assertions
    assert os.path.isdir(target_path)
    assert target_path.exists()

@pytest.mark.parametrize("path, recursive, expected_exception", [
    ("non_existent_path/file_name", False, FileExistsError), # Should fail if parent doesn't exist (standard os.mkdir behavior)
])
def test_mkdir_failure_nonexistent_parent(tmp_path, path, recursive, expected_exception):
    """Test failure when the parent directory does not exist and recursive=False."""
    
    # The path provided here (e.g., 'non_existent_path/file_name') 
    # will not exist in tmp_path yet, leading to failure if we use os.mkdir.
    target_path = tmp_path / path
    
    # Ensure the parent directory does not exist
    parent = tmp_path / path.split(os.sep)[0]
    if parent.exists():
        shutil.rmtree(parent)

    # Assert that the expected exception is raised
    with pytest.raises(expected_exception):
        mkdir(str(target_path), recursive=recursive)

@pytest.mark.parametrize("path, recursive, expected_exception", [
    ("existing_dir", True, FileExistsError), # os.makedirs raises FileExistsError if target already exists
    ("existing_dir", False, FileExistsError), # os.mkdir raises FileExistsError if target already exists
])
def test_mkdir_failure_already_exists(tmp_path, path, recursive, expected_exception):
    """Test failure when the directory already exists."""
    
    target_path = tmp_path / path
    
    # Ensure the directory exists before the test runs
    os.makedirs(str(target_path))

    # Assert that the expected exception is raised
    with pytest.raises(expected_exception):
        mkdir(str(target_path), recursive=recursive)

def test_mkdir_no_args_raises_error():
    """Test that calling mkdir without a path raises a TypeError."""
    
    # The function signature requires 'path'.
    with pytest.raises(TypeError):
        # We must ensure the function is called in a way that fails argument checking
        # (Though Python's runtime typing usually catches this, we test the argument count)
        mkdir()

# Note: Testing kwargs behavior (e.g., mode) is complex and highly OS-dependent 
# for standard library calls, but the basic functionality (path and recursive flag) 
# is covered by the above tests.
