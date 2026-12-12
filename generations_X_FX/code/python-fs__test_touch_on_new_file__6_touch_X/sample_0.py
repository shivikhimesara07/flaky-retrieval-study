import os
import os.path
import time
import pytest
import fs
from .setup import *

def test_touch_creates_new_file():
    """Tests that touch creates a file if it does not exist."""
    new_file = os.path.join(TEST_DIR, "new_file_creation.txt")

    # Ensure it doesn't exist before the test starts
    if os.path.exists(new_file):
        os.remove(new_file)

    # Execute the function
    fs.touch(new_file)

    # Assert creation
    assert os.path.exists(new_file) is True

    # Cleanup
    os.remove(new_file)

def test_touch_updates_existing_file_timestamp():
    """Tests that touch updates the modification timestamp of an existing file."""
    file_path = os.path.join(TEST_DIR, "existing_file_update.txt")

    # Setup: Create a file and wait a moment to ensure a noticeable timestamp difference
    with open(file_path, 'w') as f:
        f.write("initial content")
    
    # Wait a short period to guarantee time difference
    time.sleep(0.1)

    # Get original modification time (mtime)
    original_mtime = os.path.getmtime(file_path)

    # Execute the function
    fs.touch(file_path)

    # Get new modification time
    new_mtime = os.path.getmtime(file_path)

    # Assert that the modification time has changed (or is very close to now)
    # Since touch usually sets the time to the current moment, it should be greater
    # than the original time and close to the time it was called.
    assert new_mtime > original_mtime
    
    # Cleanup
    os.remove(file_path)

def test_touch_handles_directory_path_error():
    """Tests that touch raises an error if the path is a directory."""
    # Use a known directory within TEST_DIR for safety
    dir_path = os.path.join(TEST_DIR, "sub_dir")
    os.makedirs(dir_path, exist_ok=True)

    # Expect an OSError or IOError when trying to open/touch a directory
    with pytest.raises(IOError): # Depending on how OPEN_FUNC handles it, IOError is typical
        fs.touch(dir_path)

    # Cleanup
    os.rmdir(dir_path)
