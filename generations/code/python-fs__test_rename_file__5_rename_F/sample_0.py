import os
import pytest
from fs.fs import rename
# Assuming the setup module provides TEST_DIR, TEST_FILE, etc.
from .setup import * 

def setup_test_files(tmp_path):
    """Helper to create necessary files for testing."""
    
    # Ensure we use the provided TEST_DIR concept, even if tmp_path is used internally
    # We assume the environment provides a mechanism to check/use TEST_DIR
    
    # Create the original file
    old_path = os.path.join(TEST_DIR, "source_file.txt")
    with open(old_path, "w") as f:
        f.write("Test content")
    return old_path

def test_rename_success():
    """Test that a file is successfully renamed from oldPath to newPath."""
    
    old_path = setup_test_files(None)
    new_path = os.path.join(TEST_DIR, "renamed_file.txt")

    # Pre-check: New file must not exist
    assert not os.path.exists(new_path)

    # Act
    rename(old_path, new_path)

    # Assert
    assert os.path.exists(new_path)
    # Verify the old file is gone
    assert not os.path.exists(old_path)

def test_rename_source_not_found():
    """Test that renaming fails if the oldPath does not exist."""
    
    non_existent_old_path = os.path.join(TEST_DIR, "missing_file.txt")
    new_path = os.path.join(TEST_DIR, "some_name.txt")

    # Act & Assert: os.rename typically raises FileNotFoundError when the source is missing
    with pytest.raises(FileNotFoundError):
        rename(non_existent_old_path, new_path)

def test_rename_destination_exists_failure():
    """
    Test that renaming fails if the newPath already exists and is a file.
    (Note: Behavior can vary by OS, but we test for the common OSError/FileExistsError).
    """
    
    # Setup: Create the destination file first
    new_path = os.path.join(TEST_DIR, "existing_target.txt")
    with open(new_path, "w") as f:
        f.write("Existing content")
        
    # Setup: Create the source file
    old_path = os.path.join(TEST_DIR, "source_to_fail.txt")
    with open(old_path, "w") as f:
        f.write("Source content")

    # Act & Assert: We expect an OSError or FileExistsError since we cannot safely overwrite
    # using standard os.rename without specialized flags.
    with pytest.raises((OSError, FileExistsError)):
        rename(old_path, new_path)
    
    # Sanity check: The source file should still exist if the rename failed
    assert os.path.exists(old_path)

def test_rename_no_op():
    """Test that renaming a file to itself succeeds without error."""
    
    old_path = setup_test_files(None)

    # Act
    try:
        rename(old_path, old_path)
    except Exception as e:
        pytest.fail(f"Renaming a file to itself raised an unexpected exception: {e}")

    # Assert: File still exists
    assert os.path.exists(old_path)

def test_rename_with_kwargs_ignored():
    """
    Test that extra keyword arguments are passed to the underlying os.rename
    and do not cause a failure.
    """
    
    old_path = setup_test_files(None)
    new_path = os.path.join(TEST_DIR, "renamed_with_args.txt")

    # Act: Pass extraneous arguments
    try:
        rename(old_path, new_path, force=True, comment="Test")
    except Exception as e:
        pytest.fail(f"Rename failed when extraneous kwargs were provided: {e}")

    # Assert: The rename succeeded
    assert os.path.exists(new_path)
    assert not os.path.exists(old_path)
