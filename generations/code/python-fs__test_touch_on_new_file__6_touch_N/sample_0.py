import os
import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime, timedelta

# We assume fs.fs.py exists and contains the function touch
# Since we are in a testing context, we import the target function.
from fs.fs import touch 

@pytest.fixture
def mock_file_handle():
    """Fixture that provides a mock file handle object."""
    mock = MagicMock()
    return mock

def get_file_mtime(path):
    """Helper function to safely get the modification time of a file."""
    if os.path.exists(path):
        return os.path.getmtime(path)
    return None

def test_touch_creates_file_and_updates_time_success(tmp_path, mocker, mock_file_handle):
    """
    Test case: File does not exist, touch succeeds via open('a+').
    The mock_file_handle must successfully close.
    """
    path = tmp_path / "new_file.txt"
    
    # 1. Setup the mock environment
    # We patch OPEN_FUNC in the module where touch is defined (fs.fs)
    mock_open_func = mocker.patch('fs.fs.OPEN_FUNC', return_value=mock_file_handle)
    
    # 2. Execute
    touch(str(path))
    
    # 3. Assertions
    assert os.path.exists(path)
    
    # Check that the file was opened correctly
    mock_open_func.assert_called_once_with(str(path), 'a+')
    
    # Check that the file handle was closed
    mock_file_handle.close.assert_called_once()
    
    # Check that utime was NOT called (since the try block succeeded)
    with patch('os') as mock_os:
        # Re-run touch to ensure the mock is fresh, though usually unnecessary
        touch(str(path))
        mock_os.utime.assert_not_called()


def test_touch_updates_existing_file_time(tmp_path, mocker, mock_file_handle):
    """
    Test case: File already exists, touch succeeds. 
    We test that the file exists and its timestamp is updated.
    """
    path = tmp_path / "existing_file.txt"
    
    # 1. Setup: Create file and set an old timestamp
    with open(path, 'w') as f:
        f.write("initial content")
    
    # Set the mtime to 1 hour ago
    old_time = datetime.now() - timedelta(hours=1)
    os.utime(path, (old_time.timestamp(), old_time.timestamp()))
    
    # 2. Setup mock (to ensure the 'a+' path is taken)
    mock_open_func = mocker.patch('fs.fs.OPEN_FUNC', return_value=mock_file_handle)
    
    # 3. Execute
    touch(str(path))
    
    # 4. Assertions
    assert os.path.exists(path)
    
    # The primary mechanism should still be the 'a+' open
    mock_open_func.assert_called_once()
    mock_file_handle.close.assert_called_once()
    
    # Since the function successfully opened and closed the file, 
    # the mtime should be updated to the current time.
    new_mtime = get_file_mtime(path)
    assert new_mtime is not None
    assert new_mtime > (datetime.now() - timedelta(seconds=1)) # Ensure it's recent


def test_touch_falls_back_to_utime_on_ioerror(tmp_path, mocker):
    """
    Test case: OPEN_FUNC raises an IOError (e.g., permission error during open).
    The fallback mechanism (os.utime) must be called.
    """
    path = tmp_path / "problematic_file.txt"
    
    # 1. Setup: Create the file first so utime has something to modify
    with open(path, 'w') as f:
        f.write("content")
        
    # 2. Setup mocks
    mock_os = mocker.patch('os')
    
    # We must mock OPEN_FUNC to raise the exception
    mocker.patch('fs.fs.OPEN_FUNC', side_effect=IOError("Simulated I/O problem"))

    # 3. Execute
    touch(str(path))
    
    # 4. Assertions
    
    # The primary mechanism failed
    mock_os.utime.assert_called_once()
    
    # Check the arguments passed to utime: (path, None)
    args, kwargs = mock_os.utime.call_args
    assert args[0] == str(path)
    assert args[1] is None


def test_touch_handles_non_existent_path_and_ioerror(tmp_path, mocker):
    """
    Test case: The path does not exist, but the open attempt fails 
    (e.g., because the parent directory is inaccessible).
    This should still trigger the utime fallback.
    """
    path = tmp_path / "non_existent_file.txt"
    
    # 1. Setup mocks
    mock_os = mocker.patch('os')
    
    # We must mock OPEN_FUNC to raise the exception
    mocker.patch('fs.fs.OPEN_FUNC', side_effect=IOError("Cannot access parent directory"))

    # 2. Execute
    touch(str(path))

    # 3. Assertions
    mock_os.utime.assert_called_once()
    
    # Ensure the file was NOT created (since the open failed)
    assert not os.path.exists(path)
    
    # NOTE: While utime is called, it will likely fail internally if the file doesn't exist.
    # We are testing that the *logic flow* (try -> except -> utime) was correctly executed.
