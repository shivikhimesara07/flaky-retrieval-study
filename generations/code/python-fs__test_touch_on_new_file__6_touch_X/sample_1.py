import os
import os.path
import time
import pytest
import fs
from .setup import *

def get_mtime(path):
    """Helper to get the modification time of a file."""
    return os.path.getmtime(path)

def test_touch_creates_new_file():
    """Tests that touch creates a file if it does not exist."""
    new_file = os.path.join(TEST_DIR, "new_file_creation.txt")

    if os.path.exists(new_file):
        os.remove(new_file)

    assert not os.path.exists(new_file)
    
    # Record time before touch
    t_before = time.time()
    
    fs.touch(new_file)
    
    # Record time after touch
    t_after = time.time()

    # Assert file exists
    assert os.path.exists(new_file) is True
    
    # Assert timestamp was updated (should be close to t_after)
    mtime = get_mtime(new_file)
    assert mtime >= t_after - 0.01 # Allow for small time drift
    
    os.remove(new_file)

def test_touch_updates_existing_file():
    """Tests that touch updates the modification time of an existing file."""
    existing_file = os.path.join(TEST_DIR, "existing_file_touch.txt")
    
    # Setup: Create the file and wait a moment to ensure distinct timestamps
    with open(existing_file, 'w') as f:
        f.write("test content")
    
    time.sleep(0.05) # Ensure measurable time difference
    
    # Record time before touch
    t_before = get_mtime(existing_file)
    
    fs.touch(existing_file)
    
    # Record time after touch
    t_after = get_mtime(existing_file)

    # Assert the time has changed significantly
    assert t_after > t_before
    
    os.remove(existing_file)

def test_touch_on_directory_raises_error():
    """Tests that touch fails when given a directory path."""
    directory_path = os.path.join(TEST_DIR, "a_directory")
    os.makedirs(directory_path)

    # Touching a directory should typically fail or raise an OSError/IOError
    with pytest.raises((IOError, OSError)):
        fs.touch(directory_path)

    os.rmdir(directory_path)
