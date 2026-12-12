import os.path
import pytest
from fs.fs import mkdir

# Assuming TEST_DIR is available from the project's setup file
# If TEST_DIR is not explicitly provided, we define a safe temporary directory for testing
@pytest.fixture(scope="module")
def temp_test_dir():
    """Fixture to provide a temporary working directory for tests."""
    # In a real project, this might come from a setup fixture.
    # We mimic the structure used in the example.
    if 'TEST_DIR' not in globals():
        TEST_DIR = "temp_test_fs"
    os.makedirs(TEST_DIR, exist_ok=True)
    yield TEST_DIR
    # Teardown: Cleanup the entire test directory
    import shutil
    shutil.rmtree(TEST_DIR)


def test_mkdir_simple_creation(temp_test_dir):
    """Tests successful creation of a single directory (recursive=True default)."""
    dir_name = "simple_dir"
    path = os.path.join(temp_test_dir, dir_name)

    if os.path.exists(path):
        os.rmdir(path)

    try:
        mkdir(path)
    except OSError as e:
        pytest.fail(f"mkdir failed unexpectedly: {e}")

    assert os.path.exists(path) is True
    os.rmdir(path)

def test_mkdir_nested_creation(temp_test_dir):
    """Tests successful creation of nested directories (recursive=True)."""
    dir_name = "a/b/c"
    path = os.path.join(temp_test_dir, dir_name)

    if os.path.exists(path):
        import shutil
        shutil.rmtree(os.path.dirname(path)) # Clean up parents if they exist

    try:
        mkdir(path)
    except OSError as e:
        pytest.fail(f"mkdir failed unexpectedly: {e}")

    assert os.path.exists(path) is True
    
    # Teardown: Clean up all nested directories
    import shutil
    shutil.rmtree(os.path.dirname(path))

def test_mkdir_non_recursive_success(temp_test_dir):
    """Tests successful creation when parent directory already exists (recursive=False)."""
    parent_dir = "parent_exists"
    child_dir = "child_not_exists"
    
    # 1. Ensure parent exists
    parent_path = os.path.join(temp_test_dir, parent_dir)
    os.makedirs(parent_path)

    # 2. Define child path
    child_path = os.path.join(temp_test_dir, parent_dir, child_dir)

    try:
        # Use recursive=False
        mkdir(child_path, recursive=False)
    except OSError as e:
        pytest.fail(f"mkdir failed unexpectedly when parent exists: {e}")

    assert os.path.exists(child_path) is True
    
    # Teardown
    os.rmdir(child_path)
    os.rmdir(parent_path)


def test_mkdir_non_recursive_failure(temp_test_dir):
    """Tests failure when trying to create a directory without recursion and parent is missing."""
    dir_name = "missing_parent/child"
    path = os.path.join(temp_test_dir, dir_name)

    # Ensure parent does not exist
    parent_path = os.path.join(temp_test_dir, "missing_parent")
    if os.path.exists(parent_path):
        import shutil
        shutil.rmtree(parent_path)

    # We expect a FileNotFoundError or similar OSError because the parent is missing
    with pytest.raises(OSError) as excinfo:
        # Use recursive=False
        mkdir(path, recursive=False)
    
    # Check if the error message suggests a path component error (depending on OS)
    assert "No such file or directory" in str(excinfo.value) or "cannot create directory" in str(excinfo.value)


def test_mkdir_already_exists_behavior(temp_test_dir):
    """Tests behavior when the directory already exists (recursive=True)."""
    dir_name = "pre_existing_dir"
    path = os.path.join(temp_test_dir, dir_name)

    # 1. Setup: Create the directory first
    os.mkdir(path)

    # 2. Test: Call mkdir again (should succeed or handle gracefully)
    try:
        mkdir(path)
    except OSError as e:
        # Depending on the underlying OS/Python version, os.makedirs might raise an OSError
        # if the directory exists, but usually, if we assume a clean environment, 
        # it should handle it or pass. Since the provided function uses os.makedirs, 
        # we expect it to handle the existing directory gracefully.
        pytest.fail(f"mkdir failed unexpectedly when directory existed: {e}")

    # 3. Assert existence
    assert os.path.exists(path) is True
    
    # Teardown
    os.rmdir(path)
