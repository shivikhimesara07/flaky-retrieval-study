import os
import os.path
import time
import pytest
import fs
import time as py_time
from .setup import *

def test_touch_on_new_file():
    """Tests that touch creates the file if it does not exist."""
    
    new_file = os.path.join(TEST_DIR, "test_touch_new.txt")

    # Ensure file does not exist
    if (os.path.exists(new_file)):
        os.remove(new_file)

    fs.touch(new_file)

    # Assert file creation
    assert os.path.exists(new_file) is True

    # Clean up
    os.remove(new_file)

def test_touch_updates_existing_file_timestamps():
    """Tests that touch updates the modification and access times of an existing file."""
    
    existing_file = os.path.join(TEST_DIR, "test_touch_existing.txt")

    # 1. Create file and wait to ensure initial timestamps are old
    with open(existing_file, 'w') as f:
        f.write("Initial content")
    
    # Wait a moment to guarantee time difference
    py_time.sleep(0.1)

    # Get initial stat
    initial_stat = os.stat(existing_file)
    initial_mtime = initial_stat.st_mtime
    initial_atime = initial_stat.st_atime

    # 2. Call touch
    fs.touch(existing_file)

    # Wait a moment after touching to ensure the new timestamps are clearly newer
    py_time.sleep(0.1)

    # 3. Get final stat
    final_stat = os.stat(existing_file)
    final_mtime = final_stat.st_mtime
    final_atime = final_stat.st_atime

    # Assert timestamps have been updated
    # We check if the final times are strictly greater than the initial times
    assert final_mtime > initial_mtime
    assert final_atime > initial_atime
    
    # Assert file content was not changed (important for touch functionality)
    with open(existing_file, 'r') as f:
        content = f.read()
    assert content == "Initial content"

    # Clean up
    os.remove(existing_file)

def test_touch_on_invalid_path():
    """Tests handling of non-existent or inaccessible paths (e.g., directories)."""
    
    # Assuming TEST_DIR exists, let's try to touch a path inside it that is not a file
    # This tests how the function handles the IOError/OS level errors.
    bad_path = os.path.join(TEST_DIR, "is_a_directory")
    
    # Ensure the bad path exists as a directory
    os.makedirs(bad_path, exist_ok=True)
    
    # We expect touch to fail if it cannot perform the file operation
    with pytest.raises((IOError, OSError)):
        fs.touch(bad_path)
        
    # Clean up the directory
    os.rmdir(bad_path)
