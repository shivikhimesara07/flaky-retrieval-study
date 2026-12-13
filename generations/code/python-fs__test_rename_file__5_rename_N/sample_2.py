import os
import pytest
from unittest.mock import patch
import tempfile
import shutil

# Assume the structure is:
# project_root/
# ├── fs/
# │   ├── fs.py (where rename is)
# │   └── tests/
# │       └── test_gen_rename_N.py (this file)

# We must import the function under test
from fs.fs import rename

@pytest.fixture
def setup_temp_files(tmp_path):
    """Fixture to create temporary files and directories."""
    # Create a temporary directory for testing
    test_dir = tmp_path / "test_dir"
    test_dir.mkdir()

    # 1. File to be renamed
    file_to_rename = test_dir / "original_file.txt"
    file_to_rename.write_text("content")

    # 2. A file that should not exist (for error testing)
    non_existent_file = test_dir / "missing_file.txt"

    # 3. A directory
    test_dir_target = test_dir / "target_dir"
    test_dir_target.mkdir()

    return {
        "test_dir": test_dir,
        "original_file": file_to_rename,
        "non_existent_file": non_existent_file,
        "target_dir": test_dir_target,
    }

def test_rename_success(setup_temp_files):
    """Test successful renaming of a file to a new name."""
    setup = setup_temp_files
    
    # Define the new path within the same directory
    new_file_path = setup["test_dir"] / "renamed_file.txt"

    # 1. Perform the rename
    result = rename(str(setup["original_file"]), str(new_file_path))

    # 2. Assertions
    # os.rename returns None on success
    assert result is None

    # Verify that the original file no longer exists
    assert not os.path.exists(setup["original_file"])
    
    # Verify that the new file exists
    assert os.path.exists(new_file_path)
    assert os.path.getsize(new_file_path) == 1 # Check content integrity (assuming initial content size)


@patch('os.rename')
def test_rename_file_not_found(mock_os_rename):
    """Test behavior when the oldPath does not exist."""
    # Simulate the scenario where the old file doesn't exist
    mock_os_rename.side_effect = FileNotFoundError
    
    # Use a path that definitely doesn't exist
    old_path = "/this/path/does/not/exist_abc123"
    new_path = "/some/new/path"

    # 1. Perform the rename
    with pytest.raises(FileNotFoundError):
        rename(old_path, new_path)

    # 2. Verify mock was called
    mock_os_rename.assert_called_once()


@patch('os.rename')
def test_rename_permission_denied(mock_os_rename):
    """Test behavior when permissions prevent the rename operation."""
    # Simulate permission denied
    mock_os_rename.side_effect = PermissionError
    
    old_path = "/protected/file.txt"
    new_path = "/some/new/path"

    # 1. Perform the rename
    with pytest.raises(PermissionError):
        rename(old_path, new_path)
    
    # 2. Verify mock was called
    mock_os_rename.assert_called_once()


@patch('os.rename')
def test_rename_is_a_directory_error(mock_os_rename):
    """Test behavior when the oldPath is a directory but OS expects a file."""
    # Simulate OS refusing to rename a directory into a file slot
    mock_os_rename.side_effect = IsADirectoryError
    
    old_path = "/some/dir"
    new_path = "/some/new/file"

    # 1. Perform the rename
    with pytest.raises(IsADirectoryError):
        rename(old_path, new_path)

    # 2. Verify mock was called
    mock_os_rename.assert_called_once()


def test_rename_passing_kwargs(setup_temp_files):
    """
    Test that additional keyword arguments are correctly passed through
    to os.rename, even if os.rename ignores them.
    """
    setup = setup_temp_files
    
    original_path = str(setup["original_file"])
    new_path = str(setup["original_file"] + "_copy")

    # We will patch os.rename and check the arguments it receives
    with patch('os.rename') as mock_os_rename:
        # Call rename with extra arguments
        rename(original_path, new_path, force=True, metadata=True)
        
        # Check that os.rename was called with the exact arguments
        mock_os_rename.assert_called_once()
        
        # Check the arguments passed to the mock
        args, kwargs = mock_os_rename.call_args
        
        # Check positional args (oldPath, newPath)
        assert args[0] == original_path
        assert args[1] == new_path
        
        # Check keyword args
        assert kwargs['force'] is True
        assert kwargs['metadata'] is True
