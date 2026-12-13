import os
import pytest
import fs
from fs.fs import mkdir

# Assuming TEST_DIR is defined in the project's setup file or fixtures
# We will simulate the presence of TEST_DIR for the test to run
try:
    # Attempt to import the setup defined in the project structure
    from .setup import TEST_DIR
except ImportError:
    # Fallback for isolated testing if setup is not available
    TEST_DIR = "temp_test_dir"
    os.makedirs(TEST_DIR, exist_ok=True)


@pytest.fixture(autouse=True)
def cleanup_test_dir():
    """Ensure the test directory is clean before and after each test."""
    yield
    # Cleanup: Remove everything created in TEST_DIR
    import shutil
    if os.path.exists(TEST_DIR):
        shutil.rmtree(TEST_DIR)


def test_mkdir_basic_non_recursive():
    """Test standard directory creation (not recursive)."""
    dir_name = "foo_non_recursive"
    path = os.path.join(TEST_DIR, dir_name)

    # Ensure it doesn't exist initially
    if os.path.exists(path):
        import shutil
        shutil.rmtree(path)

    # Act
    mkdir(path, recursive=False)

    # Assert
    assert os.path.exists(path) is True

    # Cleanup
    os.rmdir(path)


def test_mkdir_basic_recursive_default():
    """Test directory creation using default (recursive=True)."""
    dir_name = "foo_recursive"
    path = os.path.join(TEST_DIR, dir_name)

    # Ensure it doesn't exist initially
    if os.path.exists(path):
        import shutil
        shutil.rmtree(path)

    # Act (using default True)
    mkdir(path)

    # Assert
    assert os.path.exists(path) is True

    # Cleanup
    os.rmdir(path)


def test_mkdir_deeply_recursive():
    """Test creating nested directories."""
    dir_name = "a/b/c"
    path = os.path.join(TEST_DIR, dir_name)

    # Ensure it doesn't exist initially
    if os.path.exists(path):
        import shutil
        shutil.rmtree(path)

    # Act
    mkdir(path)

    # Assert
    assert os.path.exists(path) is True
    assert os.path.exists(os.path.join(TEST_DIR, "a")) is True
    assert os.path.exists(os.path.join(TEST_DIR, "a/b")) is True

    # Cleanup
    import shutil
    shutil.rmtree(os.path.join(TEST_DIR, "a"))


def test_mkdir_existing_directory_non_recursive():
    """Test behavior when target directory exists (non-recursive)."""
    dir_name = "foo_exists"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Create the directory first
    os.makedirs(path)

    # Act & Assert: Should raise FileExistsError when non-recursive
    with pytest.raises(FileExistsError):
        mkdir(path, recursive=False)

    # Cleanup
    os.rmdir(path)


def test_mkdir_existing_directory_recursive():
    """Test behavior when target directory exists (recursive)."""
    dir_name = "foo_exists"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Create the directory first
    os.makedirs(path)

    # Act & Assert: Should not raise an error when recursive
    try:
        mkdir(path, recursive=True)
    except Exception as e:
        pytest.fail(f"mkdir raised an unexpected exception when directory existed: {e}")

    # Cleanup
    os.rmdir(path)
