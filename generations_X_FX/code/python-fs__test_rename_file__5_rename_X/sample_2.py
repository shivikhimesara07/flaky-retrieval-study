import os
import pytest
from fs.fs import rename
from .setup import * # Assuming TEST_DIR, TEST_FILE, etc., are defined here

def create_dummy_file(path):
    """Helper function to create a temporary file for testing."""
    with open(path, 'w') as f:
        f.write("test content")

def test_rename_success():
    """Tests successful renaming of a file."""
    old_path = os.path.join(TEST_DIR, "old_file.txt")
    new_path = os.path.join(TEST_DIR, "new_file.txt")

    # Setup
    create_dummy_file(old_path)
    
    # Ensure destination does not exist initially
    if os.path.exists(new_path):
        os.remove(new_path)

    # Action
    try:
        rename(old_path, new_path)
    except Exception as e:
        pytest.fail(f"Rename failed unexpectedly: {e}")

    # Assertions
    assert os.path.exists(new_path) is True
    assert os.path.exists(old_path) is False

    # Teardown
    if os.path.exists(new_path):
        os.remove(new_path)

def test_rename_source_not_found():
    """Tests renaming when the source file does not exist."""
    old_path = os.path.join(TEST_DIR, "non_existent_source.txt")
    new_path = os.path.join(TEST_DIR, "target.txt")

    # Ensure target does not exist
    if os.path.exists(new_path):
        os.remove(new_path)

    # Action & Assertion
    # os.rename raises FileNotFoundError if the source does not exist
    with pytest.raises(FileNotFoundError):
        rename(old_path, new_path)

def test_rename_destination_exists():
    """
    Tests renaming when the destination file already exists.
    os.rename behavior typically overwrites the destination on successful rename.
    """
    old_path = os.path.join(TEST_DIR, "file_to_move.txt")
    new_path = os.path.join(TEST_DIR, "existing_target.txt")

    # Setup: Create both source and destination
    create_dummy_file(old_path)
    create_dummy_file(new_path)

    # Action
    try:
        rename(old_path, new_path)
    except Exception as e:
        pytest.fail(f"Rename failed unexpectedly when destination exists: {e}")

    # Assertions
    # Check that the destination file now contains content from the old source (or is the merged result)
    # For simple os.rename on most systems, the old file replaces the new file.
    assert os.path.exists(new_path) is True
    assert os.path.exists(old_path) is False
    
    # Verify content update (if we assume replacement/overwrite)
    with open(new_path, 'r') as f:
        content = f.read()
    assert "test content" in content

    # Teardown
    if os.path.exists(new_path):
        os.remove(new_path)
