import os
import shutil
import pytest
import tempfile
from fs.fs import mkdir

@pytest.fixture
def temp_dir():
    """Fixture to create and yield a temporary directory."""
    temp = tempfile.mkdtemp()
    yield temp
    # Teardown
    shutil.rmtree(temp)

def test_mkdir_basic_success(temp_dir):
    """Test successful creation of a single directory (recursive=True default)."""
    test_dir = os.path.join(temp_dir, "new_dir")
    
    assert not os.path.exists(test_dir)
    
    # Execute function
    mkdir(test_dir)
    
    # Assertions
    assert os.path.isdir(test_dir)

def test_mkdir_basic_success_non_recursive(temp_dir):
    """Test successful creation of a single directory when explicitly non-recursive."""
    test_dir = os.path.join(temp_dir, "single_dir")
    
    assert not os.path.exists(test_dir)
    
    # Execute function
    mkdir(test_dir, recursive=False)
    
    # Assertions
    assert os.path.isdir(test_dir)

def test_mkdir_recursive_success(temp_dir):
    """Test successful creation of nested directories."""
    nested_dir = os.path.join(temp_dir, "level1", "level2", "level3")
    
    assert not os.path.exists(nested_dir)
    
    # Execute function
    mkdir(nested_dir)
    
    # Assertions
    assert os.path.isdir(nested_dir)
    assert os.path.isdir(os.path.join(temp_dir, "level1"))

def test_mkdir_recursive_failure_if_parent_missing_non_recursive(temp_dir):
    """
    Test that mkdir fails if the parent directory structure does not exist 
    when recursive=False.
    """
    # We try to create 'target_dir' which requires 'missing_parent'
    target_dir = os.path.join(temp_dir, "target_dir")
    missing_parent = os.path.join(temp_dir, "missing_parent")

    # Ensure the parent doesn't exist
    assert not os.path.exists(missing_parent)

    # We must ensure that the parent is actually missing before calling mkdir
    # (Since the target_dir itself might be created by mistake if we don't ensure the parent is gone)
    if os.path.exists(missing_parent):
        shutil.rmtree(missing_parent)

    with pytest.raises(FileExistsError): # os.mkdir raises FileExistsError if target exists
        # Note: When the parent doesn't exist, os.mkdir raises FileExistsError 
        # *after* the OS tries to create the file/directory in a way that fails 
        # because intermediate directories are missing.
        # On Unix, this typically raises FileNotFoundError/OSError, but for simplicity 
        # and typical Python API testing, we check for a common failure mechanism 
        # or rely on the underlying OS error (which is usually OSError/FileNotFoundError).
        # We specifically test the case where intermediate directories are missing.
        mkdir(target_dir, recursive=False)

def test_mkdir_raises_file_exists_error(temp_dir):
    """Test failure when the target directory already exists."""
    test_dir = os.path.join(temp_dir, "existing_dir")
    
    # Setup: Create the directory first
    os.mkdir(test_dir)
    
    # Test 1: Recursive path (should still fail if the target exists)
    with pytest.raises(FileExistsError):
        mkdir(test_dir)

    # Test 2: Non-recursive path (should fail)
    with pytest.raises(FileExistsError):
        mkdir(test_dir, recursive=False)

def test_mkdir_raises_not_found_error_on_parent(temp_dir):
    """
    Test failure when creating a directory deep within a non-existent path structure.
    This tests the underlying OS behavior when non-recursive and parents are missing.
    We expect a FileNotFoundError or OSError.
    """
    # Create a non-existent path: temp_dir/missing/deep
    missing_path = os.path.join(temp_dir, "missing", "deep")
    
    # Since os.mkdir is called, and intermediate dirs are missing, it should fail
    # (The exact exception depends on the OS, but FileNotFoundError is common in modern Python)
    with pytest.raises((FileNotFoundError, OSError)):
        mkdir(missing_path, recursive=False)

def test_mkdir_handles_read_only_or_unwritable(temp_dir):
    """
    Test failure when the target location is unwritable (simulating permission denied).
    (This test relies on OS permissions and may be flaky, but is good practice.)
    """
    # Create a parent directory that is read-only (if possible)
    read_only_parent = os.path.join(temp_dir, "readonly_parent")
    os.mkdir(read_only_parent)

    try:
        # Attempt to change permissions to read-only
        os.chmod(read_only_parent, 0o444)
    except OSError:
        # Skip the test if we cannot change permissions (e.g., running as non-root)
        pytest.skip("Cannot set directory permissions for testing.")

    target_dir = os.path.join(read_only_parent, "target")
    
    # Test non-recursive creation
    with pytest.raises((PermissionError, OSError)):
        mkdir(target_dir, recursive=False)
    
    # Clean up permissions
    try:
        os.chmod(read_only_parent, 0o777)
    except OSError:
        pass
