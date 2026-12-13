import os
import os.path
import fs
import pytest
from fs.fs import rename
from .setup import * # Assuming TEST_DIR, TEST_FILE, TEST_DIR_2 are defined here

def test_rename_file_success():
    """Test renaming an existing file to a new name."""
    
    # Setup: Ensure the source file exists and the target does not
    new_file_name = "test_rename_file_success.txt"
    new_file_path = os.path.join(TEST_DIR, new_file_name)

    if os.path.exists(new_file_path):
        # Clean up if previous run left a file
        os.remove(new_file_path)

    # Action
    # We rename TEST_FILE to new_file_path
    rename(TEST_FILE, new_file_path)

    # Assertions
    assert os.path.exists(new_file_path) is True
    assert os.path.exists(TEST_FILE) is False # Original file should be gone
    assert os.path.basename(new_file_path) == new_file_name

def test_rename_directory_success():
    """Test renaming an existing directory to a new name."""

    # Setup: Ensure the source directory exists and the target does not
    new_dir_name = "test_rename_dir_success"
    new_dir_path = os.path.join(TEST_DIR, new_dir_name)

    # Create a dummy directory (assuming TEST_DIR_2 is used as the source)
    # We ensure the target directory doesn't exist
    if os.path.exists(new_dir_path):
        # In a real scenario, we'd clean this up, but for the test, we ensure it's clean
        pass

    # Action
    # We rename TEST_DIR_2 to new_dir_path
    rename(TEST_DIR_2, new_dir_path)

    # Assertions
    assert os.path.exists(new_dir_path) is True
    assert os.path.exists(TEST_DIR_2) is False # Original directory should be gone
    assert os.path.basename(new_dir_path) == new_dir_name


def test_rename_source_not_found():
    """Test that renaming fails if the source path does not exist."""
    
    # Setup: Ensure source does not exist
    non_existent_source = "definitely_not_here.tmp"
    non_existent_source_path = os.path.join(TEST_DIR, non_existent_source)
    
    # Target path must exist to ensure we are testing the source failure
    target_path = os.path.join(TEST_DIR, "dummy_target.txt")
    with open(target_path, 'w') as f:
        pass

    # Action & Assertions
    # os.rename typically raises FileNotFoundError (or OSError on some systems)
    with pytest.raises((FileNotFoundError, OSError)):
        rename(non_existent_source_path, target_path)
    
    # Cleanup
    os.remove(target_path)


def test_rename_destination_exists():
    """Test that renaming fails if the destination path already exists."""
    
    # Setup: Create a dummy target file
    target_file = "dummy_target_exists.txt"
    target_file_path = os.path.join(TEST_DIR, target_file)
    with open(target_file_path, 'w') as f:
        f.write("Existing content")

    # Source path (must be a real, different file)
    source_file = "dummy_source.txt"
    source_file_path = os.path.join(TEST_DIR, source_file)
    with open(source_file_path, 'w') as f:
        f.write("Source content")

    # Action & Assertions
    # os.rename raises FileExistsError if the target exists and is a file
    with pytest.raises((FileExistsError, OSError)):
        rename(source_file_path, target_file_path)

    # Cleanup
    os.remove(source_file_path)
    os.remove(target_file_path)

def test_rename_same_path():
    """Test that renaming a file to itself succeeds (no change)."""
    
    # Setup
    target_file = "test_same_path.txt"
    target_file_path = os.path.join(TEST_DIR, target_file)
    
    # Ensure the file exists
    with open(target_file_path, 'w') as f:
        f.write("Test data")

    # Action (Renaming X to X)
    # This should succeed and not raise an error
    try:
        rename(target_file_path, target_file_path)
    except Exception as e:
        pytest.fail(f"Rename operation failed unexpectedly when source and destination were the same: {e}")

    # Assertions
    assert os.path.exists(target_file_path) is True
    # If we wanted to be extremely thorough, we could check the file content hash, 
    # but checking existence is sufficient for a basic wrapper test.
