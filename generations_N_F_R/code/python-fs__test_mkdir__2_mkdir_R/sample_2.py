import os.path
import pytest
import fs
import shutil
# Assuming the test environment provides TEST_DIR setup
# If we were in a real project structure, we would need to mock or import the setup.
# For this exercise, we assume the required setup imports are available.
from .setup import TEST_DIR


@pytest.fixture(scope="function")
def setup_and_teardown():
    """Fixture to ensure a clean testing environment."""
    test_dir = os.path.join(TEST_DIR, "test_run_dir")
    
    # Clean up any previous run directory
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)

    # Ensure the base directory exists
    os.makedirs(test_dir, exist_ok=True)

    yield test_dir

    # Teardown: clean up the created directory
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)


def test_mkdir_successful_basic(setup_and_teardown):
    """Test successful creation of a single directory (recursive=True default)."""
    test_dir = setup_and_teardown
    dir_name = "foo"
    path = os.path.join(test_dir, dir_name)

    assert not os.path.exists(path)

    fs.mkdir(path)

    assert os.path.exists(path) is True


def test_mkdir_successful_deep_recursive(setup_and_teardown):
    """Test successful creation of a deeply nested directory."""
    test_dir = setup_and_teardown
    dir_name = "a/b/c/d"
    path = os.path.join(test_dir, dir_name)

    assert not os.path.exists(path)

    fs.mkdir(path)

    assert os.path.exists(path) is True


def test_mkdir_success_non_recursive(setup_and_teardown):
    """Test successful creation when intermediate directories already exist."""
    test_dir = setup_and_teardown
    
    # Setup: create the parent directory
    parent_dir = os.path.join(test_dir, "parent")
    os.makedirs(parent_dir)
    
    # Target path: parent/child
    dir_name = "child"
    path = os.path.join(parent_dir, dir_name)

    assert not os.path.exists(path)

    # This should succeed because the parent exists and the child is atomic
    fs.mkdir(path, recursive=False)

    assert os.path.exists(path) is True


def test_mkdir_failure_non_recursive_missing_parent(setup_and_teardown):
    """Test failure when non-recursive mkdir is called and parent does not exist."""
    test_dir = setup_and_teardown
    dir_name = "missing_parent/child"
    path = os.path.join(test_dir, dir_name)

    # The parent directory (missing_parent) is not created
    assert not os.path.exists(os.path.join(test_dir, "missing_parent"))
    
    with pytest.raises(FileNotFoundError):
        fs.mkdir(path, recursive=False)


def test_mkdir_failure_already_exists(setup_and_teardown):
    """Test failure when the target directory already exists."""
    test_dir = setup_and_teardown
    dir_name = "duplicate_dir"
    path = os.path.join(test_dir, dir_name)

    # First call succeeds
    fs.mkdir(path)
    
    # Second call should fail
    with pytest.raises(FileExistsError):
        fs.mkdir(path)
        
    # Check if it also fails when trying to create a nested structure that already exists
    # Note: os.makedirs raises FileExistsError if the target directory already exists.
    with pytest.raises(FileExistsError):
        fs.mkdir(os.path.join(path, "sub"))


def test_mkdir_kwargs_pass_through(setup_and_teardown):
    """Test that kwargs are passed through (e.g., mode, although Python's os.mkdir behavior is complex)."""
    test_dir = setup_and_teardown
    dir_name = "kwargs_test"
    path = os.path.join(test_dir, dir_name)

    # We cannot easily test file mode changes across all OSes,
    # but we can ensure the function accepts and passes the argument.
    # We rely on the underlying OS behavior, but this test verifies the signature.
    try:
        fs.mkdir(path, mode=0o777)
        assert os.path.exists(path)
    except Exception as e:
        # On some systems, setting mode on creation might raise an error, 
        # but we assert that the call itself completed successfully.
        if 'FileExistsError' not in str(e) and 'FileNotFoundError' not in str(e):
             raise e
