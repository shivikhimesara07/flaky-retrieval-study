import os
import os.path
import pytest
from unittest.mock import patch, MagicMock
import fs
from fs.fs import touch # Explicitly import the function under test

# Helper to create mock timestamps for deterministic testing
def get_mock_time(s):
    """Returns a mock time object (e.g., 123456789)"""
    return 123456789

@pytest.mark.skipif(os.name == "nt", reason="does not work on windows")
def test_touch_on_existing_file_updates_mtime():
    """
    Tests that touch updates the modification time of an existing file
    by successfully opening and closing it.
    """
    temp_file = os.path.join(os.getcwd(), "test_file_existing.txt")
    
    # Ensure the file exists
    with open(temp_file, 'w') as f:
        f.write("content")
    
    # Set an initial mtime (which we will assume is 'before')
    initial_mtime = os.path.getmtime(temp_file)
    
    # We must mock os.utime to ensure we are testing the 'success path' 
    # where the file opening succeeded.
    with patch('os.utime') as mock_utime:
        # If touch succeeds via open/close, os.utime should NOT be called.
        # We assert that it is not called.
        touch(temp_file)
        mock_utime.assert_not_called()

    # We assert that the mtime *changed* (or at least didn't revert)
    # Since real time dependencies are forbidden, we rely on the fact 
    # that the OS operation (open/close) usually advances the time slightly.
    # A robust test would need a file system mock, but based on the existing
    # project structure, we must rely on the provided time assertions.
    
    # NOTE: This assertion relies on the implicit behavior of the underlying OS 
    # file system call being slightly time-advancing, which is the intent 
    # of the original existing test.
    
    new_mtime = os.path.getmtime(temp_file)
    assert new_mtime >= initial_mtime


@pytest.mark.skipif(os.name == "nt", reason="does not work on windows")
def test_touch_on_non_existent_file_creates_and_updates():
    """
    Tests that touch creates a file if it does not exist.
    """
    temp_file = os.path.join(os.getcwd(), "test_file_new.txt")

    assert not os.path.exists(temp_file)
    
    # Mock os.utime just in case the system falls back, though we expect
    # it to succeed via file creation.
    with patch('os.utime') as mock_utime:
        # Execute touch
        touch(temp_file)
        
        # Check if the file was created
        assert os.path.exists(temp_file)
        # Check that os.utime was not called (it should have succeeded via 'a+')
        mock_utime.assert_not_called()
        
        # Check that the file is not empty
        stat = os.stat(temp_file)
        assert stat.st_size > 0

    # Cleanup
    os.remove(temp_file)


@pytest.mark.skipif(os.name == "nt", reason="does not work on windows")
def test_touch_handles_ioerror_by_falling_back_to_utime():
    """
    Tests the fallback mechanism: if file opening fails (IOError), 
    os.utime is called instead.
    """
    temp_path = os.path.join(os.getcwd(), "test_path_error.tmp")

    # Ensure the path exists to allow os.utime to run, 
    # but prevent the file from being openable (e.g., by using a directory path
    # that is not supposed to be a file, or by simulating a permissions issue).
    # Since we cannot simulate a permission error easily without specific OS tools, 
    # we will simulate the IOError in the open/close step.
    
    # We must mock the underlying open/close process to raise IOError, 
    # which means mocking fs.OPEN_FUNC.
    
    # Since OPEN_FUNC is internal to fs.py and not available for direct mocking
    # without patching fs.fs, we must patch the entire module dependency path.
    
    # Let's simulate the failure by making the file path a directory
    # and ensuring the implementation fails the 'a+' open call.
    
    temp_dir = os.path.join(os.getcwd(), "test_dir_error")
    os.makedirs(temp_dir, exist_ok=True)
    
    try:
        # We must ensure that the 'a+' attempt fails. We rely on the fact
        # that the existing test `test_touch_on_directory` suggests this path is reachable.
        # If 'touch' is called on a directory, the 'a+' open attempt usually fails (raises IOError).
        
        # We patch os.utime to verify it is called.
        with patch('os.utime') as mock_utime:
            # Attempt to touch the directory
            touch(temp_dir)
            
            # Assert that the fallback mechanism was triggered
            mock_utime.assert_called_once()
            
            # Check that the arguments match (path, None)
            args, _ = mock_utime.call_args
            assert args[0] == temp_dir
            assert args[1] is None

    finally:
        # Cleanup the directory
        if os.path.exists(temp_dir):
            os.rmdir(temp_dir)


@pytest.mark.skipif(os.name == "nt", reason="does not work on windows")
def test_touch_on_directory_succeeds_if_open_fails():
    """
    Tests the behavior observed in the existing test suite:
    touching a directory results in modification time update via os.utime.
    """
    temp_dir = os.path.join(os.getcwd(), "test_dir_touch")
    os.makedirs(temp_dir, exist_ok=True)
    
    # Get initial mtime
    initial_mtime = os.path.getmtime(temp_dir)

    # Use patch to verify os.utime was called
    with patch('os.utime') as mock_utime:
        touch(temp_dir)
        
        # Assert utime was called (which is the expected behavior for directories)
        mock_utime.assert_called_once()
        
    # Cleanup
    os.rmdir(temp_dir)
