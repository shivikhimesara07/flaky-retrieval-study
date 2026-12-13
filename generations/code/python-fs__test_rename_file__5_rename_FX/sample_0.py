import os
import pytest
from fs.fs import rename
from .setup import * # Assuming setup provides TEST_DIR, TEST_FILE, etc.

@pytest.fixture(scope="function")
def setup_files():
    """Fixture to create a source file for testing rename."""
    source_file = os.path.join(TEST_DIR, "source.txt")
    
    # Ensure the source file exists for the test
    with open(source_file, 'w') as f:
        f.write("This is the source content.")
    
    yield source_file
    
    # Teardown: Clean up the source file
    if os.path.exists(source_file):
        os.remove(source_file)


def test_rename_success(setup_files):
    """Tests that the file is successfully renamed."""
    old_file = setup_files
    new_file = os.path.join(TEST_DIR, "renamed_target.txt")

    # Pre-check: Ensure the target does not exist before renaming
    if os.path.exists(new_file):
        os.remove(new_file)

    # Act
    rename(old_file, new_file)

    # Assert 1: The new file exists
    assert os.path.exists(new_file) is True

    # Assert 2: The old file no longer exists
    assert os.path.exists(old_file) is False

    # Teardown: Clean up the renamed file
    if os.path.exists(new_file):
        os.remove(new_file)


def test_rename_nonexistent_source():
    """Tests that renaming fails if the source file does not exist."""
    nonexistent_file = os.path.join(TEST_DIR, "missing.txt")
    target_file = os.path.join(TEST_DIR, "target.txt")

    # Act & Assert: os.rename raises FileNotFoundError if the source is missing
    with pytest.raises(FileNotFoundError):
        rename(nonexistent_file, target_file)
        
    # Clean up (if the target somehow existed)
    if os.path.exists(target_file):
        os.remove(target_file)


def test_rename_overwrite_existing_target(setup_files):
    """Tests that renaming overwrites an existing file at the destination path."""
    old_file = setup_files
    new_file = os.path.join(TEST_DIR, "existing_target.txt")

    # Setup: Create an existing target file
    with open(new_file, 'w') as f:
        f.write("OLD CONTENT")

    # Act
    rename(old_file, new_file)

    # Assert 1: The new file exists
    assert os.path.exists(new_file) is True

    # Assert 2: The content was overwritten (check if the new content is present)
    with open(new_file, 'r') as f:
        content = f.read()
        assert "This is the source content." in content

    # Assert 3: The old file no longer exists
    assert os.path.exists(old_file) is False

    # Teardown: Clean up the overwritten file
    if os.path.exists(new_file):
        os.remove(new_file)
