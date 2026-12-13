import os.path
import fs
import pytest
from .setup import *

# Note: Assuming TEST_DIR and TEST_FILE are defined in .setup
# and that TEST_FILE is a valid, existing file path within TEST_DIR.

def test_rename_file_success():
    """
    Tests that a file can be successfully renamed from oldPath to newPath.
    """
    old_file_name = "old_test_rename.txt"
    new_file_name = "new_test_rename.txt"

    old_path = os.path.join(TEST_DIR, old_file_name)
    new_path = os.path.join(TEST_DIR, new_file_name)

    # Setup: Ensure the old file exists
    # We assume TEST_FILE is available and exists per the project setup
    fs.rename(TEST_FILE, old_path) 
    
    # Check initial state
    assert os.path.exists(old_path) is True
    assert os.path.exists(new_path) is False

    try:
        # Action: Perform the rename operation
        fs.rename(old_path, new_path)

        # Assertions: Check the state after rename
        assert os.path.exists(new_path) is True
        assert os.path.exists(old_path) is False

    finally:
        # Teardown: Clean up the new file
        if os.path.exists(new_path):
            os.remove(new_path)

def test_rename_source_not_found():
    """
    Tests that rename raises an appropriate exception if the source file does not exist.
    """
    non_existent_old_path = os.path.join(TEST_DIR, "does_not_exist.txt")
    new_path = os.path.join(TEST_DIR, "temp_new.txt")

    # os.rename typically raises FileNotFoundError or OSError
    with pytest.raises((FileNotFoundError, OSError)):
        fs.rename(non_existent_old_path, new_path)

def test_rename_destination_exists_overwrites():
    """
    Tests that rename successfully overwrites the destination file if it exists.
    (Standard os.rename behavior on most systems).
    """
    old_file_name = "overwrite_source.txt"
    new_file_name = "overwrite_dest.txt"

    old_path = os.path.join(TEST_DIR, old_file_name)
    new_path = os.path.join(TEST_DIR, new_file_name)

    # Setup: Ensure both paths are set up for testing overwrite
    # 1. Create the source file
    with open(old_path, "w") as f:
        f.write("Source content")
    # 2. Create the destination file (which must exist)
    with open(new_path, "w") as f:
        f.write("Old destination content")

    # Action: Perform the rename operation (overwriting new_path)
    try:
        fs.rename(old_path, new_path)

        # Assertions: Check that the new file exists and its content matches the source
        assert os.path.exists(new_path) is True
        with open(new_path, "r") as f:
            content = f.read()
            assert content == "Source content"
        
        # Check that the old source file is gone
        assert os.path.exists(old_path) is False

    finally:
        # Teardown: Clean up
        if os.path.exists(new_path):
            os.remove(new_path)
