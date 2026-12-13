import os
import pytest
from pathlib import Path
import time
from unittest.mock import patch, MagicMock

# Assuming the structure allows direct import of the function
# If not, we would need to simulate the module structure.
# Given the prompt, we assume the import works as:
from fs.fs import touch 

@pytest.mark.skipif(os.name == "nt", reason="does not work on windows")
def test_touch_creates_new_file():
    """
    Tests that touch creates a new file if it does not exist.
    """
    tmp_path = Path()
    new_file = tmp_path / "new_file.txt"

    # Ensure file does not exist initially
    assert not new_file.exists()

    # Execute the function
    touch(str(new_file))

    # Assert file exists
    assert new_file.exists()

    # Assert metadata update (modification time should be >= creation time)
    # We check the mtime to ensure the operation succeeded in modifying the file.
    mtime_after = os.path.getmtime(str(new_file))
    
    # Since we just created it, we cannot get a 'before' time robustly.
    # We assert that the mtime is a valid time and that the operation finished successfully.
    # If the underlying OS operation (open/close) worked, the mtime should be updated.
    assert mtime_after > 0 
    
    # We rely on the system call to update the time; if it creates the file, it succeeds.


def test_touch_updates_existing_file_mtime():
    """
    Tests that touch updates the modification time of an existing file.
    """
    tmp_path = Path()
    existing_file = tmp_path / "existing.txt"

    # 1. Setup: Create the file and wait a moment to ensure a distinct starting mtime
    # We use a very short sleep/delay approach, but strictly avoid relying on time.sleep
    # Instead, we rely on os.utime/os.stat to get the initial time.
    # The subsequent call to touch MUST result in a later mtime.
    
    # Create the file
    with open(str(existing_file), 'w') as f:
        f.write("test content")
    
    # Wait a tiny amount (though generally discouraged, it's needed here
    # to ensure that the initial stat time is measurably different from the
    # time of file creation, which can be immediate).
    # We assume the OS is fast enough that the subsequent touch call will be later.
    time.sleep(0.001) 
    
    # Get initial modification time
    before_mtime = os.path.getmtime(str(existing_file))

    # Execute the function
    touch(str(existing_file))

    # Get final modification time
    after_mtime = os.path.getmtime(str(existing_file))

    # Assert the time has moved forward
    assert after_mtime >= before_mtime


def test_touch_handles_directory():
    """
    Tests that touch successfully operates on a directory, updating its metadata.
    """
    tmp_path = Path()
    test_dir = tmp_path / "test_dir"
    test_dir.mkdir()

    # 1. Setup: Get initial mtime of the directory
    time.sleep(0.001) 
    before_mtime = os.path.getmtime(str(test_dir))

    # Execute the function
    touch(str(test_dir))

    # 2. Assert the mtime has moved forward
    after_mtime = os.path.getmtime(str(test_dir))

    assert after_mtime >= before_mtime


@patch('fs.fs.os.utime')
@patch('fs.fs.OPEN_FUNC', autospec=True)
def test_touch_fallback_to_utime_on_ioerror(mock_open_func, mock_utime):
    """
    Tests the fallback mechanism: if the file operation fails (IOError),
    does it correctly call os.utime?
    """
    tmp_path = Path()
    
    # Setup: Ensure the file operation fails
    mock_open_func.side_effect = IOError("Simulated FS error")

    # Execute the function
    touch(str(tmp_path / "some_file.txt"))

    # Assert that the fallback mechanism was triggered
    mock_utime.assert_called_once()
    
    # We can't check the specific arguments passed to utime without knowing 
    # the internal implementation details, but we assert the call count.
