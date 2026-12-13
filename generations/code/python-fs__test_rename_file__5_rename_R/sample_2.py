import os
import fs
import pytest
from .setup import *

def test_rename_file_success():
    """Test renaming an existing file to a new name/location."""

    # 1. Define the target path
    new_file_name = "renamed_file.txt"
    new_file_path = os.path.join(TEST_DIR, new_file_name)

    # 2. Check if the target already exists (precondition check)
    if os.path.exists(new_file_path):
        # We assume the test runner cleans up, but good practice to check
        raise ValueError("Target file %s already exists!" % new_file_path)

    # 3. Perform the rename
    fs.rename(TEST_FILE, new_file_path)

    # 4. Assertions
    assert os.path.exists(new_file_path) is True
    # Optional but robust check: ensure the original file is gone
    assert os.path.exists(TEST_FILE) is False


def test_rename_directory_success():
    """Test renaming an existing directory to a new name/location."""

    # 1. Define the target path
    new_dir_name = "renamed_directory"
    new_dir_path = os.path.join(TEST_DIR, new_dir_name)

    # 2. Check if the target already exists
    if os.path.exists(new_dir_path):
        raise ValueError("Target directory %s already exists!" % new_dir_path)

    # 3. Perform the rename
    fs.rename(TEST_DIR_2, new_dir_path)

    # 4. Assertions
    assert os.path.exists(new_dir_path) is True
    # Optional but robust check: ensure the original directory is gone
    assert os.path.exists(TEST_DIR_2) is False


def test_rename_target_exists_raises_error():
    """Test that renaming fails if the target path already exists."""
    
    new_dir_name = "existing_target_dir"
    new_dir_path = os.path.join(TEST_DIR, new_dir_name)

    # Setup the target directory manually for this specific test case
    os.makedirs(new_dir_path)

    # Test using a valid source (TEST_FILE) and the existing target
    with pytest.raises(OSError): # os.rename might raise OSError or FileExistsError depending on OS/Python version
        fs.rename(TEST_FILE, new_dir_path)
