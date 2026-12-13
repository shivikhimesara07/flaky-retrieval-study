import pytest
import os
from unittest.mock import patch, MagicMock

# The function under test
# from fs.fs import rename # We assume this is accessible, but since we are writing the test file, 
# we must ensure the import path is correct relative to the project structure.
# For the purpose of this self-contained test file, we will assume the import works.
from fs.fs import rename 


@patch('os.rename')
def test_rename_success(mock_os_rename):
    """Test case where the rename operation succeeds."""
    old_path = "/tmp/old_file.txt"
    new_path = "/tmp/new_file.txt"
    
    # Set the mock to return a boolean True to simulate success
    mock_os_rename.return_value = True
    
    result = rename(old_path, new_path)
    
    # Assert that os.rename was called correctly
    mock_os_rename.assert_called_once_with(old_path, new_path)
    
    # Assert the function returns the expected result
    assert result is True


@patch('os.rename')
def test_rename_not_found(mock_os_rename):
    """Test case where the old file does not exist (FileNotFoundError)."""
    old_path = "/tmp/nonexistent_file.txt"
    new_path = "/tmp/target_file.txt"
    
    # Simulate the OS raising a FileNotFoundError
    mock_os_rename.side_effect = FileNotFoundError(f"[Errno 2] No such file or directory: '{old_path}'")
    
    with pytest.raises(FileNotFoundError):
        rename(old_path, new_path)
        
    mock_os_rename.assert_called_once()


@patch('os.rename')
def test_rename_permission_denied(mock_os_rename):
    """Test case where permission is denied (PermissionError)."""
    old_path = "/root/secret_file.txt"
    new_path = "/tmp/target_file.txt"
    
    # Simulate the OS raising a PermissionError
    mock_os_rename.side_effect = PermissionError(f"[Errno 13] Permission denied: '{old_path}'")
    
    with pytest.raises(PermissionError):
        rename(old_path, new_path)
        
    mock_os_rename.assert_called_once()


@patch('os.rename')
def test_rename_io_error(mock_os_rename):
    """Test case where a generic I/O error occurs."""
    old_path = "/tmp/source.txt"
    new_path = "/tmp/dest.txt"
    
    # Simulate a general OSError (e.g., disk full)
    mock_os_rename.side_effect = OSError("Disk is full")
    
    with pytest.raises(OSError):
        rename(old_path, new_path)
        
    mock_os_rename.assert_called_once()


@patch('os.rename')
def test_rename_with_kwargs(mock_os_rename):
    """Test that kwargs are passed through to os.rename, even if os.rename ignores them."""
    old_path = "/tmp/old.txt"
    new_path = "/tmp/new.txt"
    
    # Use a mock return value
    mock_os_rename.return_value = True
    
    # Call with custom keywords
    result = rename(old_path, new_path, force=True, metadata=b'some_data')
    
    # Assert that the function returns the expected result
    assert result is True
    
    # Assert that the mock received the arguments including the kwargs
    mock_os_rename.assert_called_once_with(old_path, new_path, force=True, metadata=b'some_data')
