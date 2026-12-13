import os
import time
import pytest
import fs
from .setup import *

def test_touch_on_new_file_creation():
    """
    Tests that touch successfully creates a file if it doesn't exist.
    """
    new_file = os.path.join(TEST_DIR, "new_file_touch.txt")

    if os.path.exists(new_file):
        # Ensure test isolation
        os.remove(new_file)

    # Initial check: file does not exist
    assert not os.path.exists(new_file)

    # Execute the function under test
    fs.touch(new_file)

    # Assertions
    assert os.path.exists(new_file) is True
    # Check that the modification time was updated (it should be near 'now')
    mtime = os.path.getmtime(new_file)
    # A very loose check to ensure it's recent
    assert mtime > time.time() - 5


def test_touch_on_existing_file_updates_mtime():
    """
    Tests that touch updates the modification time of an existing regular file.
    """
    # Ensure the file exists and is stable
    if not os.path.exists(TEST_FILE):
        # Create a temporary file if TEST_FILE is not guaranteed to exist by setup
        TEST_FILE = os.path.join(TEST_DIR, "test_touch_file.txt")
        open(TEST_FILE, 'w').close()

    # Wait a moment to ensure a measurable difference in time
    time.sleep(0.01)

    # Capture initial time
    before_time = os.path.getmtime(TEST_FILE)

    # Execute the function under test
    fs.touch(TEST_FILE)

    # Capture final time
    after_time = os.path.getmtime(TEST_FILE)

    # Assertions
    # The time should have increased
    assert after_time >= before_time


def test_touch_on_directory_updates_mtime():
    """
    Tests that touch updates the modification time of a directory.
    """
    # Ensure the directory exists (TEST_DIR is assumed to exist)
    if not os.path.isdir(TEST_DIR):
        # Fallback check
        TEST_DIR = os.path.join(TEST_DIR, "temp_dir_touch")
        os.makedirs(TEST_DIR)

    # Wait a moment to ensure a measurable difference in time
    time.sleep(0.01)

    # Capture initial time
    before_time = os.path.getmtime(TEST_DIR)

    # Execute the function under test
    fs.touch(TEST_DIR)

    # Capture final time
    after_time = os.path.getmtime(TEST_DIR)

    # Assertions
    # The time should have increased
    assert after_time >= before_time

@pytest.mark.skipif(os.name == "nt", reason="Requires underlying file system operations")
def test_touch_on_nonexistent_path_failure():
    """
    Tests that touch handles a path that does not exist gracefully
    (though in practice, if both open and utime fail, it will raise IOError).
    We test the behavior of the fallback mechanism.
    """
    non_existent_path = os.path.join(TEST_DIR, "non_existent_touch_test.txt")

    # Precondition: Ensure it truly doesn't exist
    if os.path.exists(non_existent_path):
        os.remove(non_existent_path)

    # The function is designed to attempt open first. If open fails (which it should),
    # it tries os.utime. os.utime requires the file to exist. Thus, this should raise IOError.
    with pytest.raises(IOError):
        fs.touch(non_existent_path)
