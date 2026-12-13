import os
import os.path
import pytest
import fs
from .setup import *

def test_rename_source_does_not_exist():
    """Test renaming when the source path does not exist."""
    
    # Use a path guaranteed not to exist
    non_existent_old_path = os.path.join(TEST_DIR, "definitely_not_here.txt")
    new_path = os.path.join(TEST_DIR, "new_file_target.txt")

    # Ensure the target doesn't exist initially to isolate the failure
    if os.path.exists(new_path):
        os.remove(new_path)

    # os.rename raises FileNotFoundError/FileNotFoundError (on POSIX systems)
    # We assert that the underlying OS function raises an OSError
    with pytest.raises(FileNotFoundError):
        fs.rename(non_existent_old_path, new_path)

def test_rename_destination_already_exists_is_file():
    """
    Test renaming a source file to a destination path that is already a file.
    This typically fails with os.rename on POSIX systems unless the target
    is a directory and the source is a file (which is implementation specific).
    """
    
    # 1. Setup: Create a source file
    source_path = os.path.join(TEST_DIR, "source_to_rename.txt")
    with open(source_path, 'w') as f:
        f.write("content")
    
    # 2. Setup: Create a destination file
    dest_path = os.path.join(TEST_DIR, "target_file.txt")
    with open(dest_path, 'w') as f:
        f.write("existing content")

    # Attempt the rename
    # We expect an OSError (like FileExistsError or similar depending on OS/Python version)
    # On POSIX systems, if the target is an existing file, os.rename usually fails.
    with pytest.raises(OSError):
        fs.rename(source_path, dest_path)

    # Ensure the source file still exists (it should not have been moved/renamed)
    assert os.path.exists(source_path) is True
    # Ensure the target file still exists
    assert os.path.exists(dest_path) is True


def test_rename_file_to_directory():
    """
    Test renaming a file to a directory path.
    Note: This behavior is OS-dependent. On POSIX, this usually fails 
    unless the directory is empty and the file is somehow absorbed (which is unlikely).
    We test for the common failure mode (OSError).
    """
    
    # 1. Setup: Create a source file
    source_file_path = os.path.join(TEST_DIR, "source_file.txt")
    with open(source_file_path, 'w') as f:
        f.write("content")
    
    # 2. Setup: Create a destination directory
    dest_dir_path = os.path.join(TEST_DIR, "target_directory")
    os.makedirs(dest_dir_path)
    
    # Attempt the rename
    # We expect an OSError since os.rename is typically restricted to file-to-file or dir-to-dir
    with pytest.raises(OSError):
        fs.rename(source_file_path, dest_dir_path)

    # Verification: The source file should still exist
    assert os.path.exists(source_file_path) is True
    # Verification: The destination directory should still exist
    assert os.path.isdir(dest_dir_path) is True
