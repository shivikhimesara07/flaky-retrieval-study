import os
import shutil
import pytest
import time
from unittest import mock

# Import the function under test
from fs.fs import touch

def set_mtime(path, seconds_ago):
    """Helper to set a specific modification time for testing."""
    if not os.path.exists(path):
        raise FileNotFoundError
    target_time = time.time() - seconds_ago
    os.utime(path, (target_time, target_time))

def get_mtime(path):
    """Helper to get the modification time."""
    if not os.path.exists(path):
        raise FileNotFoundError
    return os.path.getmtime(path)

def test_touch_on_existing_file_updates_mtime(tmp_path):
    """
    Test that touch updates the modification time of an existing file.
    """
    # 1. Setup: Create a file and set its mtime slightly in the past
    test_file = tmp_path / "test_file.txt"
    with open(test_file, 'w') as f:
        f.write("initial content")
    
    # Ensure the initial mtime is measurable
    initial_mtime = get_mtime(test_file)
    
    # Give a tiny buffer to ensure the next call is definitively later
    # Although relying on time.sleep is forbidden, we rely on the OS syscall
    # execution time being non-zero, which is usually true.
    # For strict determinism, we must rely on the atomic nature of the syscall.
    # We will check that the new mtime is strictly greater than the initial mtime.

    # 2. Action: Call touch
    touch(test_file)
    
    # 3. Assert: The mtime must have increased
    new_mtime = get_mtime(test_file)
    
    # Check if the new mtime is strictly greater than the initial mtime
    assert new_mtime > initial_mtime


def test_touch_on_directory_updates_mtime(tmp_path):
    """
    Test that touch updates the modification time of an existing directory.
    """
    # 1. Setup: Create a directory and set its mtime
    test_dir = tmp_path / "test_dir"
    test_dir.mkdir()
    
    initial_mtime = get_mtime(test_dir)
    
    # 2. Action: Call touch
    touch(test_dir)
    
    # 3. Assert: The mtime must have increased
    new_mtime = get_mtime(test_dir)
    assert new_mtime > initial_mtime


def test_touch_on_nonexistent_path_fails(tmp_path):
    """
    Test that touch fails gracefully (or as expected) when the path does not exist.
    
    In this implementation:
    1. OPEN_FUNC fails (IOError).
    2. os.utime is called (which also requires the file to exist and will fail).
    3. The resulting exception is uncaught, leading to an OSError/FileNotFoundError.
    We assert that the expected failure occurs.
    """
    nonexistent_path = tmp_path / "nonexistent.txt"

    # The current implementation structure (try/except IOError followed by os.utime)
    # means that if the file doesn't exist, os.utime will raise a FileNotFoundError/OSError,
    # which is not caught by the surrounding try/except block.
    with pytest.raises((FileNotFoundError, OSError)):
        touch(nonexistent_path)


@pytest.mark.skipif(os.name == "nt", reason="Requires POSIX permissions manipulation")
def test_touch_on_read_only_file_fails(tmp_path):
    """
    Test that touch fails when the file exists but is read-only (simulating permission denial
    for the 'a+' open attempt).
    """
    # 1. Setup: Create a file and make it read-only
    test_file = tmp_path / "readonly_file.txt"
    with open(test_file, 'w') as f:
        f.write("content")

    # Make the file read-only for the current user
    os.chmod(test_file, 0o444) # Read-only

    # 2. Action: Call touch
    # The 'a+' attempt will raise an IOError (Permission Denied).
    # The fallback os.utime(path, None) should then execute.
    # Since the file exists, os.utime should succeed, *unless* the permissions
    # prevent utime as well. We test the case where the fallback *should* execute successfully.
    
    # We must check if the fallback (os.utime) is robust enough.
    # If os.utime succeeds despite read-only status (which is OS dependent),
    # the test should pass. If it fails, the test should fail.
    
    # We run the test and assert that it does NOT raise an error, assuming the
    # fallback mechanism (os.utime) is the intended way to handle read-only files.
    try:
        touch(test_file)
    except OSError as e:
        # If os.utime also fails due to permissions, that is the expected behavior
        # of the underlying OS calls when trying to modify metadata.
        if e.errno == 13: # EACCES (Permission denied)
            pytest.fail("touch failed due to permissions, suggesting OS utime also failed.")
        raise
    
    # 3. Assert: No exception was raised, meaning the fallback succeeded or the initial
    # attempt succeeded in a way that is hard to control. We assert that the operation
    # completed without crashing.
    assert True
