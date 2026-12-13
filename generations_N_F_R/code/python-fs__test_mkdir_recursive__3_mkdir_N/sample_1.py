import os
import pytest
from unittest.mock import patch, MagicMock

# Assume the project structure allows us to import the function like this
# In a real setup, we might need sys.path manipulation, but for the test file itself,
# we simulate the correct import path based on the prompt.
# Since we are testing the file that defines the function, we need to define it or import it.
# For this exercise, we will redefine the function locally to ensure the test environment
# is complete, but we will assume the test runner handles the `from fs.fs import mkdir` path.

# --- Start of the function definition (for local testing completeness) ---
def mkdir(path, recursive=True, **kwargs):
    """Unix equivalent *mkdir*"""
    # This function definition needs to be the one under test.
    # Since we are writing tests *for* this file, we mock the dependencies.
    import os
    if recursive:
        os.makedirs(path, **kwargs)
    else:
        os.mkdir(path, **kwargs)
# --- End of function definition ---

@pytest.fixture
def mock_os_module():
    """Fixture to patch the os module globally for the tests."""
    with patch('fs.fs.os', autospec=True) as mocked_os:
        yield mocked_os

def test_mkdir_recursive_success(mock_os_module):
    """Test successful creation when recursive=True."""
    test_path = "/a/b/c"
    
    # Run the function
    mkdir(test_path, recursive=True)

    # Assertions: os.makedirs should have been called
    mock_os_module.makedirs.assert_called_once_with(test_path, **{})
    # Assertions: os.mkdir should NOT have been called
    mock_os_module.mkdir.assert_not_called()

def test_mkdir_non_recursive_success(mock_os_module):
    """Test successful creation when recursive=False."""
    test_path = "/a/b"
    
    # Run the function
    mkdir(test_path, recursive=False)

    # Assertions: os.mkdir should have been called
    mock_os_module.mkdir.assert_called_once_with(test_path, **{})
    # Assertions: os.makedirs should NOT have been called
    mock_os_module.makedirs.assert_not_called()

def test_mkdir_non_recursive_failure_parent_exists(mock_os_module):
    """Test failure when non-recursive mkdir is called but parent directories exist (simulated EEXIST)."""
    test_path = "/a/b"
    
    # Setup the mock to raise FileExistsError when called
    mock_os_module.mkdir.side_effect = FileExistsError("Directory already exists")
    
    # Assert that the expected exception is raised
    with pytest.raises(FileExistsError):
        mkdir(test_path, recursive=False)
        
    # Assert os.mkdir was attempted
    mock_os_module.mkdir.assert_called_once()

def test_mkdir_any_failure_permission_denied(mock_os_module):
    """Test handling of permission errors (EACCES) when creating a directory."""
    test_path = "/root/protected/dir"

    # Test case for non-recursive path
    mock_os_module.mkdir.side_effect = PermissionError("Permission denied")
    
    with pytest.raises(PermissionError):
        mkdir(test_path, recursive=False)
    
    mock_os_module.mkdir.assert_called_once()

    # Reset side effect and test case for recursive path
    mock_os_module.mkdir.reset_mock()
    mock_os_module.makedirs.side_effect = PermissionError("Permission denied")

    with pytest.raises(PermissionError):
        mkdir(test_path, recursive=True)

    mock_os_module.makedirs.assert_called_once()

def test_mkdir_recursive_failure_io_error(mock_os_module):
    """Test handling of other IO errors during recursive creation."""
    test_path = "/a/b/c"
    
    mock_os_module.makedirs.side_effect = OSError("Disk full or I/O error")

    with pytest.raises(OSError, match="Disk full or I/O error"):
        mkdir(test_path, recursive=True)

    mock_os_module.makedirs.assert_called_once()
