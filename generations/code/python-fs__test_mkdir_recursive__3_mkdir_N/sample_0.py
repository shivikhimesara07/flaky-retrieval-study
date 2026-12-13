import os
import pytest
from unittest.mock import patch, call

# We are testing the function from fs.fs
# Since we are writing the tests in the context of fs/tests, 
# we assume the target module is accessible as 'fs.fs'
from fs.fs import mkdir

@pytest.mark.parametrize("recursive, expected_function", [
    (True, 'os.makedirs'),
    (False, 'os.mkdir'),
])
@patch('fs.fs.os')
def test_mkdir_calls_correct_os_function(mock_os, recursive, expected_function):
    """
    Tests that mkdir calls os.makedirs when recursive=True and os.mkdir when recursive=False.
    """
    test_path = "/test/path"
    
    # Execute the function under test
    mkdir(test_path, recursive=recursive)
    
    # Assert that the correct underlying os function was called
    mock_os.assert_called_once()
    
    if recursive:
        mock_os.makedirs.assert_called_once_with(test_path, **{})
        mock_os.mkdir.assert_not_called()
    else:
        mock_os.mkdir.assert_called_once_with(test_path, **{})
        mock_os.makedirs.assert_not_called()

@patch('fs.fs.os')
def test_mkdir_with_kwargs_passes_through(mock_os):
    """
    Tests that keyword arguments are correctly passed to the underlying os function.
    """
    test_path = "/complex/path"
    kwargs = {"mode": 0o777, "exist_ok": True}
    
    # Test recursive=True (os.makedirs)
    mkdir(test_path, recursive=True, **kwargs)
    mock_os.makedirs.assert_called_once_with(test_path, **kwargs)
    
    # Reset mock and test recursive=False (os.mkdir)
    mock_os.reset_mock()
    mkdir(test_path, recursive=False, **kwargs)
    mock_os.mkdir.assert_called_once_with(test_path, **kwargs)


@patch('fs.fs.os.makedirs')
def test_mkdir_success_recursive(mock_makedirs):
    """
    Tests successful execution of mkdir when recursive=True.
    """
    test_path = "/new/directory"
    # Simulate success (mock_makedirs returns None by default)
    result = mkdir(test_path, recursive=True)
    
    mock_makedirs.assert_called_once_with(test_path, **{})
    assert result is None # mkdir functions usually return None

@patch('fs.fs.os.mkdir')
def test_mkdir_success_non_recursive(mock_mkdir):
    """
    Tests successful execution of mkdir when recursive=False.
    """
    test_path = "/new/directory"
    # Simulate success
    result = mkdir(test_path, recursive=False)
    
    mock_mkdir.assert_called_once_with(test_path, **{})
    assert result is None

@patch('fs.fs.os.makedirs')
def test_mkdir_handles_failure_recursive(mock_makedirs):
    """
    Tests how mkdir handles exceptions (e.g., FileExistsError) when recursive=True.
    """
    test_path = "/existing/directory"
    
    # Configure mock to raise a specific OSError
    mock_makedirs.side_effect = OSError(17, "File exists")
    
    with pytest.raises(OSError) as excinfo:
        mkdir(test_path, recursive=True)
    
    assert excinfo.value.errno == 17

@patch('fs.fs.os.mkdir')
def test_mkdir_handles_failure_non_recursive(mock_mkdir):
    """
    Tests how mkdir handles exceptions (e.g., FileExistsError) when recursive=False.
    """
    test_path = "/existing/directory"

    # Configure mock to raise a specific OSError
    mock_mkdir.side_effect = OSError(17, "File exists")

    with pytest.raises(OSError) as excinfo:
        mkdir(test_path, recursive=False)

    assert excinfo.value.errno == 17
