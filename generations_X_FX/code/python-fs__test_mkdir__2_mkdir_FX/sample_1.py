import os
import pytest
from fs.fs import mkdir
from .setup import *  # Assuming TEST_DIR and other fixtures/setup utilities are here

# Fixture to ensure a clean environment for each test
@pytest.fixture
def setup_test_directory():
    """Ensures the test directory exists and cleans up afterwards."""
    test_path = os.path.join(TEST_DIR, "test_mkdir_temp")
    os.makedirs(test_path, exist_ok=True)
    yield test_path
    # Teardown: Clean up the created directory and its contents
    try:
        import shutil
        shutil.rmtree(test_path)
    except OSError as e:
        print(f"Error during teardown: {e}")


def test_mkdir_basic_success(setup_test_directory):
    """Tests successful creation of a single directory (non-recursive)."""
    dir_name = "simple_dir"
    path = os.path.join(setup_test_directory, dir_name)

    # Ensure it doesn't exist initially
    assert not os.path.exists(path)

    mkdir(path, recursive=False)

    # Assert creation
    assert os.path.exists(path) is True

    # Cleanup
    os.rmdir(path)


def test_mkdir_recursive_success(setup_test_directory):
    """Tests successful creation of nested directories (recursive=True)."""
    dir_name = "nested/deep"
    path = os.path.join(setup_test_directory, dir_name)

    # Ensure it doesn't exist initially
    assert not os.path.exists(path)

    # Should create 'nested' and 'nested/deep'
    mkdir(path, recursive=True)

    # Assert creation
    assert os.path.exists(path) is True

    # Cleanup
    try:
        import shutil
        shutil.rmtree(os.path.join(setup_test_directory, "nested"))
    except OSError as e:
        print(f"Error during recursive teardown: {e}")


def test_mkdir_non_recursive_failure_if_exists(setup_test_directory):
    """Tests that mkdir(recursive=False) fails if the directory already exists."""
    dir_name = "existing_dir"
    path = os.path.join(setup_test_directory, dir_name)

    # Setup: Create the directory manually first
    os.mkdir(path)

    # Assert that calling mkdir(recursive=False) raises an OSError (File exists)
    with pytest.raises(OSError):
        mkdir(path, recursive=False)

    # Cleanup
    os.rmdir(path)


def test_mkdir_recursive_success_with_parents(setup_test_directory):
    """Tests that mkdir successfully creates directories where parents don't exist."""
    dir_name = "a/b/c"
    path = os.path.join(setup_test_directory, dir_name)

    # Note: The test relies on recursive=True (default) to handle the missing parents 'a' and 'a/b'
    mkdir(path)

    # Assert creation
    assert os.path.exists(path) is True

    # Cleanup (Need to clean up the whole structure)
    try:
        import shutil
        shutil.rmtree(os.path.join(setup_test_directory, "a"))
    except OSError as e:
        print(f"Error during recursive teardown: {e}")
