import os
import time
import pytest
import fs
from .setup import *

def test_touch_creates_new_file():
    """
    Tests that fs.touch successfully creates a file if it does not exist.
    """
    new_file = os.path.join(TEST_DIR, "new_file_touch.txt")

    # Ensure the file does not exist before starting the test
    if os.path.exists(new_file):
        os.remove(new_file)

    # Act
    fs.touch(new_file)

    # Assert
    assert os.path.exists(new_file) is True
    
    # Check if the file size is non-zero (since 'a+' is used)
    assert os.path.getsize(new_file) > 0

def test_touch_updates_timestamp_of_existing_file():
    """
    Tests that fs.touch updates the modification time of an existing file.
    """
    file_path = os.path.join(TEST_DIR, "existing_file_touch.txt")

    # 1. Setup: Create a file with an old timestamp
    with open(file_path, 'w') as f:
        f.write("Initial content.")
    
    # Manually set the mtime far in the past
    old_time = time.time() - 3600  # 1 hour ago
    os.utime(file_path, (old_time, old_time))

    # Wait a short moment to ensure the current time is distinct from the old time
    time.sleep(0.01) 
    current_time = time.time()

    # 2. Act: Run touch
    fs.touch(file_path)

    # 3. Assert: Check the new timestamps
    stat = os.stat(file_path)
    
    # The modification time (st_mtime) should be close to the current time
    # We allow a small tolerance (e.g., 1 second) because of system timing
    assert abs(stat.st_mtime - current_time) < 1.0
    
    # The access time (st_atime) should also be updated
    assert abs(stat.st_atime - current_time) < 1.0

def test_touch_on_nonexistent_file_and_check_creation_status():
    """
    A robust test checking the outcome when the file did not exist (revisiting the creation path).
    """
    new_file = os.path.join(TEST_DIR, "nonexistent_check.txt")
    
    # Ensure it definitely doesn't exist
    if os.path.exists(new_file):
        os.remove(new_file)

    # Act
    fs.touch(new_file)

    # Assert
    assert os.path.exists(new_file)
    
    # Check that the file was created (size > 0, as 'a+' was used)
    assert os.path.getsize(new_file) > 0
