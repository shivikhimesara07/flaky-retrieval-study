import os.path
import pytest
import fs.fs
from fs.fs import mkdir
import shutil

# Assuming TEST_DIR is configured via .setup, as per the provided example
# If running in a real environment, TEST_DIR would need to be defined or fixture-provided.
# We assume its availability here.

@pytest.fixture
def setup_and_teardown(request):
    """
    Fixture to ensure a clean slate for each test.
    We assume TEST_DIR exists and is manageable.
    """
    test_dir = os.path.join(request.node.name.split('_')[0], "test_temp")
    
    # Ensure a clean temporary directory exists for this test run
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
    os.makedirs(test_dir, exist_ok=True)

    yield test_dir

    # Teardown: Clean up all created files/directories
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)


def test_mkdir_basic_recursive(setup_and_teardown):
    """Test mkdir with default recursive=True."""
    path = os.path.join(setup_and_teardown, "new_dir_recursive")
    
    # Cleanup before starting (shouldn't exist)
    if os.path.exists(path):
        shutil.rmtree(path)

    # Act
    mkdir(path)

    # Assert
    assert os.path.exists(path) is True
    assert os.path.isdir(path) is True

    # Teardown
    os.rmdir(path)


def test_mkdir_basic_non_recursive(setup_and_teardown):
    """Test mkdir with recursive=False."""
    path = os.path.join(setup_and_teardown, "new_dir_non_recursive")
    
    # Cleanup before starting
    if os.path.exists(path):
        shutil.rmtree(path)

    # Act
    mkdir(path, recursive=False)

    # Assert
    assert os.path.exists(path) is True
    assert os.path.isdir(path) is True

    # Teardown
    os.rmdir(path)


def test_mkdir_nested_recursive(setup_and_teardown):
    """Test mkdir creating deep nested directories when recursive=True."""
    path = os.path.join(setup_and_teardown, "a", "b", "c")
    
    # Cleanup before starting
    if os.path.exists(path):
        shutil.rmtree(path)

    # Act
    mkdir(path)

    # Assert
    assert os.path.exists(path) is True
    assert os.path.isdir(path) is True

    # Teardown
    shutil.rmtree(os.path.join(setup_and_teardown, "a"))


def test_mkdir_raises_error_if_parent_does_not_exist_non_recursive(setup_and_teardown):
    """Test mkdir raises FileNotFoundError if parent path doesn't exist and recursive=False."""
    
    # Target path relies on a parent that we ensure does not exist
    non_existent_parent = os.path.join(setup_and_teardown, "missing_parent")
    target_path = os.path.join(non_existent_parent, "target")

    # Ensure parent doesn't exist
    if os.path.exists(non_existent_parent):
        shutil.rmtree(non_existent_parent)

    # Act & Assert
    with pytest.raises(OSError) as excinfo:
        # os.mkdir requires the parent to exist
        mkdir(target_path, recursive=False)
    
    # Check if the error relates to the directory not existing (standard OSError/FileNotFoundError)
    assert "No such file or directory" in str(excinfo.value)


def test_mkdir_handles_existing_directory_recursive(setup_and_teardown):
    """Test mkdir succeeds silently when the directory already exists (recursive=True)."""
    path = os.path.join(setup_and_teardown, "existing_dir")
    
    # Setup: Create the directory first
    os.makedirs(path)
    assert os.path.exists(path)

    # Act: Run mkdir again
    try:
        mkdir(path)
    except Exception as e:
        pytest.fail(f"mkdir failed when directory already existed: {e}")

    # Assert: Directory still exists
    assert os.path.exists(path) is True

    # Teardown
    os.rmdir(path)


def test_mkdir_raises_error_if_directory_exists_non_recursive(setup_and_teardown):
    """Test mkdir raises FileExistsError when the directory already exists (recursive=False)."""
    path = os.path.join(setup_and_teardown, "existing_dir_fail")
    
    # Setup: Create the directory first
    os.makedirs(path)
    assert os.path.exists(path)

    # Act & Assert
    with pytest.raises(FileExistsError):
        mkdir(path, recursive=False)

    # Teardown
    os.rmdir(path)
