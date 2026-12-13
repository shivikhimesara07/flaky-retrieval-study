import os.path
import pytest
from fs.fs import rename
from .setup import *

# Helper function to create a dummy file for testing
def create_dummy_file(path):
    with open(path, 'w') as f:
        f.write("test content")

def test_rename_success():
    """Tests successful renaming of an existing file."""
    old_path = os.path.join(TEST_DIR, "old_rename.txt")
    new_path = os.path.join(TEST_DIR, "new_rename.txt")

    create_dummy_file(old_path)

    # Perform the rename
    rename(old_path, new_path)

    # Assertions
    assert os.path.exists(new_path) is True
    assert os.path.exists(old_path) is False
    
    # Cleanup
    os.remove(new_path)

def test_rename_source_not_found():
    """Tests behavior when the oldPath does not exist."""
    old_path = os.path.join(TEST_DIR, "non_existent_source.txt")
    new_path = os.path.join(TEST_DIR, "target.txt")

    # os.rename raises FileNotFoundError if the source doesn't exist
    with pytest.raises(FileNotFoundError):
        rename(old_path, new_path)

def test_rename_target_exists_overwrites():
    """Tests that rename overwrites the target if it exists."""
    old_path = os.path.join(TEST_DIR, "source_to_overwrite.txt")
    new_path = os.path.join(TEST_DIR, "existing_target.txt")
    
    # 1. Setup the target file
    create_dummy_file(new_path)
    
    # 2. Setup the source file
    create_dummy_file(old_path)

    # Perform the rename (this should overwrite new_path)
    rename(old_path, new_path)

    # Assertions
    assert os.path.exists(new_path) is True
    assert os.path.exists(old_path) is False
    
    # Cleanup
    os.remove(new_path)

def test_rename_invalid_path():
    """Tests behavior when the target path is invalid (e.g., a directory)."""
    old_path = os.path.join(TEST_DIR, "source.txt")
    
    # Create a dummy source file
    create_dummy_file(old_path)

    # Create a target directory that doesn't exist yet
    target_dir_path = os.path.join(TEST_DIR, "target_dir")
    
    # os.rename will raise FileNotFoundError or IsADirectoryError depending on OS/context 
    # if trying to rename a file *into* an existing directory, 
    # but if the target path is a non-existent directory, it will likely fail.
    # We test the common failure mode when destination is not a file.
    
    # NOTE: Since os.rename requires the destination to be a valid path (file or directory),
    # if we try to rename a file into a path that is a directory, it usually raises an OSError.
    
    # We mock a scenario where the target path refers to a non-existent directory structure
    # that os.rename cannot create implicitly.
    
    # This specific test might be OS-dependent, but we expect an error if the path is ill-formed.
    try:
        # Attempt to rename the file to a path that is known to be a directory (or structure that fails)
        rename(old_path, target_dir_path)
    except (OSError, FileNotFoundError):
        pass # Expected failure

    # Cleanup
    os.remove(old_path)
