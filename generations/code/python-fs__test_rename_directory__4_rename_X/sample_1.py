import os
import os.path
import pytest
# Assuming standard project structure where fs.fs is available
from fs.fs import rename
from .setup import * 

# --- Helper functions (Mocking standard setup/teardown implied by existing tests) ---
# Note: In a real project, setup fixtures would handle these, but we mimic the manual style.

def create_file(path, content="test content"):
    """Creates a temporary file for testing."""
    with open(path, 'w') as f:
        f.write(content)

def create_dir(path):
    """Creates a temporary directory for testing."""
    os.makedirs(path, exist_ok=True)

# --- Test Cases ---

def test_rename_file_success():
    """Test successful renaming of a file."""
    old_file_path = os.path.join(TEST_DIR, "old_file.txt")
    new_file_path = os.path.join(TEST_DIR, "new_file.txt")

    # Setup
    create_file(old_file_path)

    # Action
    rename(old_file_path, new_file_path)

    # Assert
    assert os.path.exists(new_file_path) is True
    assert os.path.exists(old_file_path) is False

    # Teardown
    os.remove(new_file_path)


def test_rename_directory_success():
    """Test successful renaming of a directory (replicating the provided example's intent)."""
    # We reuse the existing logic structure for directory renaming
    rename_to = "test_rename_dir"
    rename_dir = os.path.join(TEST_DIR, rename_to)
    
    old_dir_name = "old_dir"
    old_dir_path = os.path.join(TEST_DIR, old_dir_name)

    # Setup
    create_dir(old_dir_path)

    # Action
    rename(old_dir_path, rename_dir)

    # Assert
    assert os.path.exists(rename_dir) is True
    assert os.path.exists(old_dir_path) is False

    # Teardown (Requires recursive deletion or relying on standard setup/teardown mechanisms)
    # For this test, we ensure the new directory is cleaned up.
    # Assuming os.rmdir works here since it should be empty.
    os.rmdir(rename_dir)


def test_rename_source_not_found():
    """Test that renaming fails if the source path does not exist."""
    non_existent_path = os.path.join(TEST_DIR, "i_do_not_exist.txt")
    target_path = os.path.join(TEST_DIR, "some_target.txt")

    # The underlying os.rename raises FileNotFoundError if the source doesn't exist
    with pytest.raises(FileNotFoundError):
        rename(non_existent_path, target_path)


def test_rename_destination_exists_overwrite():
    """
    Test renaming over an existing file. 
    os.rename typically overwrites the destination on POSIX systems.
    """
    old_file_path = os.path.join(TEST_DIR, "source.txt")
    new_file_path = os.path.join(TEST_DIR, "target.txt")

    # Setup: Create the destination file first
    create_file(new_file_path, "original target content")
    
    # Setup: Create the source file
    create_file(old_file_path, "new source content")

    # Action
    # os.rename overwrites by default
    rename(old_file_path, new_file_path)

    # Assert that the file exists and the content is from the source
    assert os.path.exists(new_file_path) is True
    with open(new_file_path, 'r') as f:
        assert f.read() == "new source content"

    # Teardown
    os.remove(new_file_path)


def test_rename_destination_exists_directory_clash():
    """
    Test renaming a file onto an existing directory. 
    This typically fails or raises an OSError/FileExistsError depending on OS.
    We test for the standard OS-level failure.
    """
    old_file_path = os.path.join(TEST_DIR, "source_file.txt")
    new_dir_path = os.path.join(TEST_DIR, "existing_directory")

    # Setup: Create the destination directory
    create_dir(new_dir_path)
    
    # Setup: Create the source file
    create_file(old_file_path)

    # Action & Assert: Expect the rename to fail because you cannot replace a directory
    # with a file (or vice versa) without explicit handling.
    with pytest.raises(OSError): 
        rename(old_file_path, new_dir_path)

    # Teardown (Cleanup the created directory if it wasn't removed by the failed rename)
    # Note: If the directory was successfully created, we clean it up.
    if os.path.exists(new_dir_path):
        os.rmdir(new_dir_path)
    if os.path.exists(old_file_path):
        os.remove(old_file_path)
