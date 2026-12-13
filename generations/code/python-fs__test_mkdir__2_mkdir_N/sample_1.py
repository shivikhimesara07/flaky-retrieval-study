import os
import tempfile
import shutil
import pytest

# Assuming the structure allows direct import from the source file
# Since we are simulating the project structure, we must ensure the source is available.
# In a real project, this import would work:
from fs.fs import mkdir 

# --- Fixtures ---

@pytest.fixture
def setup_dirs():
    """Creates a temporary directory structure for testing."""
    temp_root = tempfile.mkdtemp()
    
    # Create a base directory
    base_dir = os.path.join(temp_root, "base")
    os.makedirs(base_dir)
    
    # Create a subdirectory
    sub_dir = os.path.join(base_dir, "sub")
    os.makedirs(sub_dir)
    
    return temp_root, base_dir, sub_dir

@pytest.fixture
def cleanup_dirs(setup_dirs):
    """Ensures the temporary directory is removed after tests."""
    temp_root, _, _ = setup_dirs
    yield temp_root
    # Teardown logic
    shutil.rmtree(temp_root)

# --- Test Cases ---

def test_mkdir_success_non_recursive(setup_dirs):
    """
    Test successful creation of a single directory (non-recursive).
    """
    temp_root, base_dir, _ = setup_dirs
    new_dir = os.path.join(base_dir, "new_single")
    
    # Ensure it doesn't exist initially
    assert not os.path.exists(new_dir)
    
    # ACT
    result = mkdir(new_dir, recursive=False)
    
    # ASSERT
    assert result is None # mkdir does not return a value
    assert os.path.isdir(new_dir)

def test_mkdir_success_recursive(setup_dirs):
    """
    Test successful creation of nested directories (recursive).
    """
    temp_root, base_dir, _ = setup_dirs
    new_deep_dir = os.path.join(base_dir, "a", "b", "c")

    # Ensure the path does not exist
    assert not os.path.exists(new_deep_dir)

    # ACT
    mkdir(new_deep_dir, recursive=True)

    # ASSERT
    assert os.path.isdir(new_deep_dir)

def test_mkdir_failure_when_parent_exists_but_not_fully_nested_and_non_recursive(setup_dirs):
    """
    Test that non-recursive mkdir fails if a parent directory doesn't exist.
    
    Note: This test relies on os.mkdir behavior, which should fail if 'a/b' is requested
    but only 'a' exists.
    """
    temp_root, base_dir, _ = setup_dirs
    # 'a' exists (base_dir), but we are trying to create 'base_dir/new_path/sub'
    # without creating 'base_dir/new_path' first.
    non_existent_path = os.path.join(base_dir, "non_existent_level", "sub")

    # ACT & ASSERT
    # We expect FileExistsError or NotADirectoryError depending on the OS/Python version
    # if we try to create a nested path using os.mkdir.
    with pytest.raises((FileNotFoundError, OSError)):
        mkdir(non_existent_path, recursive=False)

def test_mkdir_failure_when_directory_already_exists_non_recursive(setup_dirs):
    """
    Test that non-recursive mkdir fails if the path already exists.
    """
    temp_root, base_dir, _ = setup_dirs
    existing_dir = os.path.join(base_dir, "already_here")
    
    # Setup: ensure it exists
    os.makedirs(existing_dir)
    
    # ACT & ASSERT
    with pytest.raises(FileExistsError):
        mkdir(existing_dir, recursive=False)

def test_mkdir_idempotence_recursive(setup_dirs):
    """
    Test that calling mkdir recursively multiple times does not raise an error
    (since os.makedirs handles this gracefully).
    """
    temp_root, base_dir, _ = setup_dirs
    deep_dir = os.path.join(base_dir, "very_deep")

    # First run (successful)
    mkdir(deep_dir, recursive=True)
    assert os.path.isdir(deep_dir)

    # Second run (should not raise FileExistsError, as os.makedirs is designed to be idempotent)
    try:
        mkdir(deep_dir, recursive=True)
    except Exception as e:
        pytest.fail(f"mkdir failed unexpectedly on second run: {e}")

def test_mkdir_behavior_when_recursive_is_false_and_path_is_intermediate(setup_dirs):
    """
    Ensure that if recursive=False, the function behaves strictly like os.mkdir,
    failing if any parent directory is missing.
    """
    temp_root, base_dir, _ = setup_dirs
    # The directory 'nonexistent_parent' doesn't exist
    nonexistent_parent = os.path.join(base_dir, "nonexistent_parent")
    
    # ACT & ASSERT
    with pytest.raises(FileNotFoundError):
        mkdir(os.path.join(nonexistent_parent, "child"), recursive=False)
