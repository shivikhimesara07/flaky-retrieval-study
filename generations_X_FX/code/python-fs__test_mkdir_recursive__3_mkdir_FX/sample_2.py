import os
import pytest
from fs.fs import mkdir
import shutil

# Assuming TEST_DIR is available from .setup

def test_mkdir_recursive_success():
    """Test that mkdir works correctly when recursive=True (default) for a deep path."""
    dir_name = "foo/bar/baz"
    path = os.path.join(TEST_DIR, dir_name)

    # Pre-check: Ensure path doesn't exist
    if os.path.exists(path):
        shutil.rmtree(path)

    # Act
    mkdir(path)

    # Assert
    assert os.path.exists(path) is True
    # Cleanup
    os.removedirs(path)

def test_mkdir_non_recursive_success():
    """Test that mkdir works correctly when recursive=False for a single directory."""
    dir_name = "single_dir"
    path = os.path.join(TEST_DIR, dir_name)

    # Pre-check: Ensure path doesn't exist
    if os.path.exists(path):
        shutil.rmtree(path)

    # Act
    mkdir(path, recursive=False)

    # Assert
    assert os.path.isdir(path) is True
    # Cleanup
    os.removedirs(path)

def test_mkdir_non_recursive_failure_missing_parent():
    """Test that mkdir fails when recursive=False and parent directory is missing."""
    # Define a path where the parent ('nonexistent_parent') does not exist initially.
    dir_name = "nonexistent_parent/child"
    path = os.path.join(TEST_DIR, dir_name)

    # Ensure the parent directory does not exist
    parent_path = os.path.join(TEST_DIR, "nonexistent_parent")
    if os.path.exists(parent_path):
        shutil.rmtree(parent_path)

    # Act & Assert: os.mkdir raises FileNotFoundError if the parent is missing
    with pytest.raises(FileNotFoundError):
        mkdir(path, recursive=False)

    # Cleanup (in case the child directory somehow got created)
    if os.path.exists(path):
        shutil.rmtree(path)

def test_mkdir_recursive_handles_existing_directory():
    """Test that mkdir (recursive) does not raise an error if the directory already exists."""
    dir_name = "exists_ok_test"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup: Create the directory first
    os.mkdir(path)
    assert os.path.exists(path)

    # Act: Call mkdir again, which should succeed (os.makedirs behavior)
    try:
        mkdir(path)
    except Exception as e:
        pytest.fail(f"mkdir raised an unexpected exception on existing directory: {e}")

    # Cleanup
    os.removedirs(path)
