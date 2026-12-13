import os.path
import pytest
import fs
from fs.fs import rename
from .setup import *

# Helper function to create a dummy file for testing
def create_dummy_file(filepath):
    """Creates a file with content for testing purposes."""
    with open(filepath, 'w') as f:
        f.write("test content")

def cleanup_file(filepath):
    """Removes a file if it exists."""
    if os.path.exists(filepath):
        os.remove(filepath)

def test_rename_file_successfully():
    """Tests successful renaming of an existing file."""
    
    # Setup
    old_file_path = os.path.join(TEST_DIR, "old_file_to_rename.txt")
    new_file_path = os.path.join(TEST_DIR, "new_file_after_rename.txt")
    create_dummy_file(old_file_path)

    # Pre-checks
    assert os.path.exists(old_file_path)
    assert not os.path.exists(new_file_path)

    # Action
    rename(old_file_path, new_file_path)

    # Assertions
    assert os.path.exists(new_file_path) is True
    assert os.path.exists(old_file_path) is False

    # Teardown
    cleanup_file(new_file_path)


def test_rename_file_source_does_not_exist():
    """Tests that renaming fails if the source file does not exist."""
    
    non_existent_old_path = os.path.join(TEST_DIR, "non_existent_source.txt")
    new_path = os.path.join(TEST_DIR, "destination_file.txt")

    # Ensure destination does not exist initially (for clean failure check)
    cleanup_file(new_path)

    # Action & Assertion (os.rename typically raises FileNotFoundError on Windows/Unix if source is missing)
    with pytest.raises((FileNotFoundError, OSError)):
        rename(non_existent_old_path, new_path)


def test_rename_file_destination_already_exists():
    """
    Tests renaming when the destination path already exists. 
    os.rename behavior varies by OS (can overwrite or raise error). 
    We test for the expected behavior (usually overwriting on Unix-like systems, 
    but we rely on the underlying os.rename behavior here).
    """
    
    old_file_path = os.path.join(TEST_DIR, "old_file_to_overwrite.txt")
    new_file_path = os.path.join(TEST_DIR, "existing_destination.txt")
    
    # Setup: Create the source file
    create_dummy_file(old_file_path)
    
    # Setup: Create the destination file that must be overwritten
    create_dummy_file(new_file_path)

    # Action
    try:
        rename(old_file_path, new_file_path)
    except OSError as e:
        # Depending on the OS, the rename might fail if the destination is not empty
        pytest.fail(f"Rename failed unexpectedly when destination exists: {e}")

    # Assertions: Source is gone, destination is still there (and potentially overwritten/modified)
    assert os.path.exists(old_file_path) is False
    assert os.path.exists(new_file_path) is True

    # Teardown
    cleanup_file(new_file_path)
