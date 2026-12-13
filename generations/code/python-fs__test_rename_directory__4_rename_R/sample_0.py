import os
import os.path
import pytest
import fs
# Assuming a setup mechanism similar to the existing tests
# If this were a real project, we would need to mock or use fixtures.
# Since the prompt provides the pattern:
from .setup import * 

# Note: We are testing the wrapper `fs.rename`, which calls os.rename.
# We rely on the existence of TEST_FILE, TEST_DIR_2, and TEST_DIR from setup.

def test_rename_file_success():
    """Test successful renaming of a file."""
    
    # 1. Setup destination path
    rename_to = "renamed_file.txt"
    new_file_path = os.path.join(TEST_DIR, rename_to)

    # 2. Ensure the destination does not exist initially
    if os.path.exists(new_file_path):
        # Clean up if previous tests failed to clean up
        os.remove(new_file_path)

    # 3. Perform the rename
    # TEST_FILE must exist from the setup
    fs.rename(TEST_FILE, new_file_path)

    # 4. Assertions
    assert os.path.exists(new_file_path) is True
    # Check that the original file no longer exists
    assert os.path.exists(TEST_FILE) is False


def test_rename_directory_success():
    """Test successful renaming of a directory."""

    # 1. Setup destination path
    rename_to = "renamed_dir"
    new_dir_path = os.path.join(TEST_DIR, rename_to)

    # 2. Ensure the destination does not exist initially
    if os.path.exists(new_dir_path):
        # Cleanup (if needed)
        import shutil
        shutil.rmtree(new_dir_path)

    # 3. Perform the rename
    # TEST_DIR_2 must exist from the setup
    fs.rename(TEST_DIR_2, new_dir_path)

    # 4. Assertions
    assert os.path.exists(new_dir_path) is True
    assert os.path.isdir(new_dir_path) is True
    # Check that the original directory no longer exists
    assert os.path.exists(TEST_DIR_2) is False


def test_rename_source_not_found():
    """Test that renaming fails if the source path does not exist."""
    
    # Use a guaranteed non-existent source path
    non_existent_source = "non_existent_source_file_12345.txt"
    destination = "some_new_name.txt"

    # We expect os.rename to raise FileNotFoundError (or OSError/FileNotFoundError depending on OS)
    with pytest.raises(FileNotFoundError):
        fs.rename(non_existent_source, destination)


def test_rename_destination_exists():
    """
    Test behavior when the destination path already exists.
    
    Note: Standard POSIX os.rename usually fails if the target exists
    and is not the same file, leading to an OSError.
    """
    
    # 1. Setup: Create a target file that we want to 'rename into'
    target_name = "existing_target.txt"
    target_path = os.path.join(TEST_DIR, target_name)
    
    # Ensure the target file exists
    with open(target_path, 'w') as f:
        f.write("This is target content.")
        
    # 2. Setup: Use an existing source file
    source_file = TEST_FILE

    # 3. Attempt the rename
    # We expect an OSError (specifically, FileExistsError might be possible on some systems, 
    # but OSError is the safest catch-all for rename failures).
    with pytest.raises((OSError, FileExistsError)):
        fs.rename(source_file, target_path)
        
    # 4. Assertions (Ensure the target file is still there and the source is still there)
    # The operation should have failed, meaning the target was not overwritten.
    assert os.path.exists(target_path) is True
    assert os.path.exists(source_file) is True
