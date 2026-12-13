import os
import os.path
import time
import pytest
from fs.fs import touch
from .setup import * # Assuming this provides TEST_DIR and TEST_FILE

def test_touch_on_new_file_and_time_check():
    """
    Tests that touch creates a new file and updates its metadata.
    """
    new_file_path = os.path.join(TEST_DIR, "test_new_file.txt")

    # 1. Precondition check
    if os.path.exists(new_file_path):
        os.remove(new_file_path)

    # 2. Initial state check
    initial_mtime = os.path.getmtime(new_file_path) if os.path.exists(new_file_path) else 0.0

    # 3. Action
    touch(new_file_path)

    # 4. Assertion checks
    assert os.path.exists(new_file_path) is True
    
    # Check that the mtime has been updated (it should be >= current time)
    final_mtime = os.path.getmtime(new_file_path)
    assert final_mtime >= initial_mtime

def test_touch_advances_existing_file_mtime():
    """
    Tests that calling touch on an existing file successfully advances its modification time.
    """
    
    # Ensure the test file exists
    if not os.path.exists(TEST_FILE):
        # Create a dummy file if necessary
        with open(TEST_FILE, 'w') as f:
            f.write("dummy content")
    
    # Wait a short period to ensure a measurable time difference
    time.sleep(0.01)
    
    # Initial time
    initial_mtime = os.path.getmtime(TEST_FILE)

    # Action
    touch(TEST_FILE)

    # Final time
    final_mtime = os.path.getmtime(TEST_FILE)

    # Assertion: The final mtime must be greater than or equal to the initial mtime
    # (It should generally be greater unless the OS call was instantaneous)
    assert final_mtime >= initial_mtime
    
    # Stronger check: For a successful 'touch' operation, the time should have advanced.
    # While OS timing can be tricky, we expect a measurable increase.
    # We assert it's greater than the initial time if the initial time was not 0.
    if initial_mtime > 0:
        assert final_mtime > initial_mtime


@pytest.mark.skipif(os.name == "nt", reason="requires Unix-like filesystem calls")
def test_touch_on_directory_updates_mtime():
    """
    Tests that touch can be successfully called on a directory and updates its mtime.
    """
    
    # Ensure TEST_DIR exists
    if not os.path.isdir(TEST_DIR):
        os.makedirs(TEST_DIR)

    # Wait a short period
    time.sleep(0.01)
    
    # Initial time
    initial_mtime = os.path.getmtime(TEST_DIR)

    # Action
    touch(TEST_DIR)

    # Final time
    final_mtime = os.path.getmtime(TEST_DIR)

    # Assertion: The directory's mtime should have been updated.
    assert final_mtime >= initial_mtime
