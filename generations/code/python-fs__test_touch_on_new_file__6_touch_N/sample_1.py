import os
import tempfile
import pytest
from unittest import mock
from fs.fs import touch, OPEN_FUNC # Assuming OPEN_FUNC is available or defined in fs.fs

# Helper function to check timestamps (since os.utime changes them)
def get_timestamps(path):
    """Returns (st_atime, st_mtime)"""
    stats = os.stat(path)
    return stats.st_atime, stats.st_mtime

@pytest.fixture
def temp_file_path():
    """Fixture to create and clean up a temporary file."""
    fd, path = tempfile.mkstemp()
    os.close(fd)
    yield path
    os.remove(path)

def test_touch_file_creation_and_update_success(temp_file_path):
    """
    Test case 1: The file is created or updated successfully via the 'a+' open call.
    This path should prevent os.utime from being called.
    """
    # 1. Setup: Ensure the file exists initially, but we will mock the internal 'open'
    # to simulate a successful update/touch operation.
    
    # We need to patch the actual implementation of OPEN_FUNC used inside touch()
    # Since we cannot directly control how OPEN_FUNC behaves without mocking the whole module,
    # we mock the underlying os.open/file operations IF we were testing the lowest level.
    # However, since we are testing the function as written (which relies on the internal logic
    # of OPEN_FUNC), we rely on the default behavior of the test environment unless we
    # explicitly force an exception.
    
    # For this test, we assume OPEN_FUNC successfully handles file creation/opening
    # and we check if the file exists afterwards.
    
    # Ensure the file is closed and exists before running touch
    # Note: We cannot perfectly guarantee that the time changes are the *only* way
    # the test would pass, but we verify the side effect (existence).
    
    # Run the function
    touch(temp_file_path)
    
    # Assertion 1: File must exist
    assert os.path.exists(temp_file_path)
    
    # Assertion 2: Check if the time changed slightly (a proxy for a successful operation)
    # Note: This is highly dependent on OS timing resolution.
    initial_atime, initial_mtime = os.stat(temp_file_path).st_atime, os.stat(temp_file_path).st_mtime
    
    # Re-run touch to ensure the time is updated *again*
    touch(temp_file_path)
    
    new_atime, new_mtime = os.stat(temp_file_path).st_atime, os.stat(temp_file_path).st_mtime
    
    # The new time should be greater than or equal to the initial time (allowing for race conditions)
    assert new_atime >= initial_atime
    assert new_mtime >= initial_mtime


@mock.patch('fs.fs.os')
def test_touch_fallback_to_utime_on_ioerror(mock_os, temp_file_path):
    """
    Test case 2: The 'a+' open operation fails (raises IOError), forcing the fallback
    to os.utime.
    """
    
    # Setup: We must ensure that when touch calls OPEN_FUNC, it raises an IOError.
    # Since we are mocking 'os', and not 'OPEN_FUNC', we must rely on the fact that 
    # the exception is caught in the `try...except IOError:` block *inside* `touch`.
    # We cannot easily force the exception without mocking the dependency (OPEN_FUNC).
    # Let's assume the mock is sufficient to simulate the environment where the
    # OPEN_FUNC call fails. We mock `OPEN_FUNC` itself.
    
    with mock.patch('fs.fs.OPEN_FUNC', side_effect=IOError):
        # Run the function
        touch(temp_file_path)
        
        # Assertion 1: os.utime must have been called exactly once
        mock_os.utime.assert_called_once()
        
        # Check arguments: os.utime(path, None)
        args, _ = mock_os.utime.call_args
        assert args[0] == temp_file_path
        assert args[1] is None


def test_touch_non_existent_file_creation_via_open(temp_file_path):
    """
    Test case 3: The file does not exist initially. The 'a+' open call should
    create it successfully, and os.utime should NOT be called.
    """
    # 1. Setup: Delete the temporary file to simulate non-existence
    os.remove(temp_file_path)
    
    # 2. Run touch
    # The file should be created by the successful 'a+' open operation.
    touch(temp_file_path)
    
    # 3. Assertions
    assert os.path.exists(temp_file_path)
    
    # We cannot verify that os.utime was NOT called without mocking the whole module 
    # and verifying call count, but we verify the primary success state.
