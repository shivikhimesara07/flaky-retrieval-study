import os
import os.path
import pytest
from fs.fs import rename
from .setup import *

def test_rename_file_success():
    """Test successful renaming of a file."""
    
    # Setup: Ensure the source file exists and the target path does not
    old_file = os.path.join(TEST_DIR, "source_file_to_rename.txt")
    new_file = os.path.join(TEST_DIR, "renamed_file.txt")

    # Create the source file
    with open(old_file, 'w') as f:
        f.write("Test content")

    # Check initial state
    assert os.path.exists(old_file) is True
    assert os.path.exists(new_file) is False

    # Act
    rename(old_file, new_file)

    # Assert
    assert os.path.exists(old_file) is False
    assert os.path.exists(new_file) is True


def test_rename_directory_success():
    """Test successful renaming of a directory."""
    
    # Setup: Ensure the source directory exists and the target path does not
    old_dir = os.path.join(TEST_DIR, "source_dir_to_rename")
    new_dir = os.path.join(TEST_DIR, "renamed_dir")

    # Create the source directory
    os.makedirs(old_dir, exist_ok=True)

    # Check initial state
    assert os.path.exists(old_dir) is True
    assert os.path.exists(new_dir) is False

    # Act
    rename(old_dir, new_dir)

    # Assert
    assert os.path.exists(old_dir) is False
    assert os.path.exists(new_dir) is True


def test_rename_source_not_found():
    """Test that renaming fails if the source path does not exist."""
    
    # Setup: Use a path that is guaranteed not to exist
    non_existent_source = os.path.join(TEST_DIR, "does_not_exist.tmp")
    target_path = os.path.join(TEST_DIR, "some_name.txt")

    # Act & Assert: os.rename raises FileNotFoundError if the source is missing
    with pytest.raises(FileNotFoundError):
        rename(non_existent_source, target_path)


def test_rename_target_exists_and_is_file():
    """
    Test behavior when the target path already exists and is a file.
    
    Note: On POSIX systems, os.rename will typically fail if the target is a file
    and the source is a directory. On Windows, it might behave differently.
    We test the common failure case (target file exists).
    """
    
    # Setup: Create a source file and an existing target file
    old_file = os.path.join(TEST_DIR, "source_file_to_move")
    target_file = os.path.join(TEST_DIR, "target_file_collision.txt")

    # Create both files
    with open(old_file, 'w') as f:
        f.write("Source content")
    with open(target_file, 'w') as f:
        f.write("Existing content")

    # Act & Assert: If the target is a file, os.rename often raises OSError
    # or PermissionError, depending on OS and permissions. We catch the general OSError.
    with pytest.raises(OSError):
        rename(old_file, target_file)
    
    # Cleanup check: Ensure the source file still exists (as the operation failed)
    assert os.path.exists(old_file) is True
    assert os.path.exists(target_file) is True


def test_rename_with_kwargs_ignored():
    """
    Test that additional kwargs are passed to os.rename (though typically ignored
    by the underlying C library implementation of os.rename).
    """
    
    # Setup
    old_file = os.path.join(TEST_DIR, "source_for_kwargs.txt")
    new_file = os.path.join(TEST_DIR, "target_after_kwargs.txt")
    
    with open(old_file, 'w') as f:
        f.write("Test")

    # Act
    # We rely on the fact that the call completes successfully, verifying the wrapping logic
    try:
        rename(old_file, new_file, extra_arg=123, another_arg='test')
    except Exception as e:
        pytest.fail(f"Rename failed unexpectedly when providing kwargs: {e}")

    # Assert
    assert os.path.exists(new_file) is True
    assert os.path.exists(old_file) is False
