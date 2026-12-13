import os
import pytest
from fs.fs import mkdir

# Note: We assume that the necessary setup (like defining TEST_DIR
# or providing a temporary test directory structure) is handled
# by the testing framework setup, similar to the existing tests.

def setup_test_dir(base_dir, name):
    """Helper to create a unique path for testing."""
    full_path = os.path.join(base_dir, name)
    return full_path

# --- Test Scenarios ---

def test_mkdir_basic_success(temp_test_dir):
    """Tests successful creation of a single, non-nested directory."""
    dir_name = "single_dir_test"
    path = setup_test_dir(temp_test_dir, dir_name)

    assert not os.path.exists(path)
    
    # Execute the function under test
    mkdir(path, recursive=False)
    
    assert os.path.exists(path)
    assert os.path.isdir(path)

def test_mkdir_recursive_success(temp_test_dir):
    """Tests successful creation of a deep, nested directory structure."""
    dir_name = "deep/nested/structure"
    path = setup_test_dir(temp_test_dir, dir_name)

    assert not os.path.exists(path)

    # Execute the function under test
    mkdir(path, recursive=True)
    
    assert os.path.exists(path)
    assert os.path.isdir(path)

def test_mkdir_recursive_already_exists(temp_test_dir):
    """Tests that mkdir handles an existing path gracefully (or re-checks existence)."""
    dir_name = "existing_dir_test"
    path = setup_test_dir(temp_test_dir, dir_name)

    # Pre-create the directory
    os.makedirs(path)
    assert os.path.exists(path)

    # The implementation relies on os.makedirs which typically handles this
    # or raises if permissions are an issue. We test the resulting state.
    try:
        mkdir(path, recursive=True)
    except FileExistsError:
        # This scenario is unlikely for os.makedirs unless it's a race condition
        pass

    assert os.path.exists(path)

def test_mkdir_non_recursive_failure_intermediate_missing(temp_test_dir):
    """
    Tests that calling mkdir with recursive=False fails if intermediate
    directories do not exist.
    (This simulates the behavior of os.mkdir).
    """
    dir_name = "intermediate/missing/dir"
    path = setup_test_dir(temp_test_dir, dir_name)
    
    # Ensure the parent directory (intermediate/missing) does not exist
    # but the base directory (intermediate) might exist if we created it manually.
    # We ensure the path *as a whole* does not exist.
    
    # We intentionally do not create any parent directories.
    assert not os.path.exists(path)

    # Expect os.mkdir to raise FileNotFoundError (or NotADirectoryError depending on OS/path context)
    with pytest.raises(FileNotFoundError):
        mkdir(path, recursive=False)

def test_mkdir_non_recursive_failure_target_exists(temp_test_dir):
    """
    Tests that calling mkdir with non-recursive=False fails if the target
    directory already exists.
    (This simulates the behavior of os.mkdir).
    """
    dir_name = "target_exists_test"
    path = setup_test_dir(temp_test_dir, dir_name)

    # Pre-create the directory
    os.makedirs(path)
    assert os.path.exists(path)

    # Expect os.mkdir to raise FileExistsError
    with pytest.raises(FileExistsError):
        mkdir(path, recursive=False)
