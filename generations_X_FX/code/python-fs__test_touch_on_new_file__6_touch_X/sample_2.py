import os
import os.path
import time
import pytest
import fs
from .setup import *

def test_touch_on_new_file():
    """
    Tests that touch successfully creates a new file.
    """
    new_file = os.path.join(TEST_DIR, "new_file_touch_creation.txt")

    # Ensure clean slate
    if os.path.exists(new_file):
        os.remove(new_file)

    fs.touch(new_file)

    # Assert file existence
    assert os.path.exists(new_file) is True

    # Assert file is empty (since 'a+' was used)
    assert os.path.getsize(new_file) == 0

    # Clean up
    os.remove(new_file)


def test_touch_on_existing_file_updates_time():
    """
    Tests that touch updates the timestamps of an existing file.
    """
    existing_file = os.path.join(TEST_DIR, "existing_file_touch_update.txt")
    
    # 1. Setup: Create a file and ensure it has specific initial timestamps
    with open(existing_file, 'w') as f:
        f.write("Initial content.")
    
    # Wait a moment to ensure timestamps are distinct
    time.sleep(0.01) 
    
    initial_stat = os.stat(existing_file)
    initial_atime = initial_stat.st_atime
    initial_mtime = initial_stat.st_mtime

    # Wait a moment before the touch operation
    time.sleep(0.01) 

    # 2. Action: Touch the file
    fs.touch(existing_file)

    # 3. Assert: Check the new timestamps
    updated_stat = os.stat(existing_file)
    updated_atime = updated_stat.st_atime
    updated_mtime = updated_stat.st_mtime

    # The access time (atime) should change
    assert updated_atime > initial_atime
    
    # The modification time (mtime) should change (since the file is opened and closed, even if nothing is written)
    assert updated_mtime > initial_mtime
    
    # Clean up
    os.remove(existing_file)
