import os
import pytest
from unittest.mock import patch
from fs.fs import rename

# Define dummy paths for testing
OLD_PATH = "/tmp/old_file.txt"
NEW_PATH = "/tmp/new_file.txt"

def test_rename_successful():
    """Test successful renaming of a file."""
    # Mock os.rename to simulate successful operation
    with patch('os.rename') as mock_os_rename:
        mock_os_rename.return_value = None
        
        # Call the function under test
        result = rename(OLD_PATH, NEW_PATH)
        
        # Assertions
        assert result is None
        mock_os_rename.assert_called_once_with(OLD_PATH, NEW_PATH)

def test_rename_not_found():
    """Test case where the oldPath does not exist."""
    # Mock os.rename to raise FileNotFoundError
    with patch('os.rename') as mock_os_rename:
        mock_os_rename.side_effect = FileNotFoundError("No such file or directory")
        
        # Assert that the expected exception is raised
        with pytest.raises(FileNotFoundError):
            rename(OLD_PATH, NEW_PATH)
        
        mock_os_rename.assert_called_once()

def test_rename_permission_denied():
    """Test case where the operation fails due to permission issues."""
    # Mock os.rename to raise PermissionError
    with patch('os.rename') as mock_os_rename:
        mock_os_rename.side_effect = PermissionError("Permission denied")
        
        # Assert that the expected exception is raised
        with pytest.raises(PermissionError):
            rename(OLD_PATH, NEW_PATH)
        
        mock_os_rename.assert_called_once()

def test_rename_destination_exists():
    """
    Test behavior when the destination file already exists. 
    (On many systems, os.rename will overwrite, but we test a failure case 
    that simulates a non-overwrite restriction if applicable, or a generic OSError).
    """
    # Simulate an OSError that might occur if the destination is restricted
    with patch('os.rename') as mock_os_rename:
        mock_os_rename.side_effect = OSError(17, "File exists") 
        
        with pytest.raises(OSError) as excinfo:
            rename(OLD_PATH, NEW_PATH)
        
        # Check if the specific error information is present
        assert "File exists" in str(excinfo.value)
        mock_os_rename.assert_called_once()

def test_rename_with_kwargs():
    """Test that arbitrary kwargs are passed through to os.rename."""
    # Although os.rename doesn't typically use extra kwargs, we ensure the wrapper handles them.
    extra_kwarg = "custom_metadata"
    
    with patch('os.rename') as mock_os_rename:
        # Setup mock to accept the extra argument (though Python's os.rename signature doesn't support it)
        # We assert that the function was called with the required positional arguments
        
        rename(OLD_PATH, NEW_PATH, extra_kwarg=True)
        
        # We can't easily inspect the exact signature used by os.rename, but we verify the core call was made.
        # We ensure the mock was called with at least two positional arguments.
        args, kwargs = mock_os_rename.call_args
        
        assert args[0] == OLD_PATH
        assert args[1] == NEW_PATH
        # Check if the kwargs were received by the mock
        assert 'custom_metadata' in kwargs

def test_rename_zero_length_paths():
    """Test handling of empty string paths."""
    
    # Test case 1: Empty old path
    with patch('os.rename') as mock_os_rename:
        mock_os_rename.side_effect = FileNotFoundError()
        with pytest.raises(FileNotFoundError):
            rename("", NEW_PATH)
        mock_os_rename.assert_called_once()

    # Test case 2: Empty new path
    with patch('os.rename') as mock_os_rename:
        mock_os_rename.side_effect = FileNotFoundError()
        with pytest.raises(FileNotFoundError):
            rename(OLD_PATH, "")
        mock_os_rename.assert_called_once()
