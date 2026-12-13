import os
import pytest
from fs.fs import rename
import shutil

# Assume TEST_DIR, TEST_FILE, and the setup fixture exist based on the provided example structure
# For a complete runnable test file, we must mock or assume these are defined in a parent scope/setup file.
# We will define a simple setup helper function here to simulate the environment.

TEST_DIR = "test_fs_rename"

@pytest.fixture(scope="module")
def setup_environment():
    """Setup and Teardown environment for file system tests."""
    os.makedirs(TEST_DIR, exist_ok=True)
    yield TEST_DIR
    # Teardown
    shutil.rmtree(TEST_DIR)

def setup_file(test_dir, filename):
    """Creates a dummy file inside the test directory."""
    filepath = os.path.join(test_dir, filename)
    with open(filepath, 'w') as f:
        f.write("test content")
    return filepath

def test_rename_success(setup_environment):
    test_dir = setup_environment
    
    old_filename = "source_file.txt"
    new_filename = "target_file.txt"
    
    old_path = os.path.join(test_dir, old_filename)
    new_path = os.path.join(test_dir, new_filename)
    
    # Setup: Create the source file
    setup_file(test_dir, old_filename)

    # Action
    rename(old_path, new_path)

    # Assertion
    assert os.path.exists(new_path) is True
    assert os.path.exists(old_path) is False
    
    # Cleanup
    os.remove(new_path)

def test_rename_source_not_found(setup_environment):
    test_dir = setup_environment
    
    old_path = os.path.join(test_dir, "nonexistent_source.txt")
    new_path = os.path.join(test_dir, "target.txt")
    
    # Action & Assertion: os.rename raises FileNotFoundError if source doesn't exist
    with pytest.raises(FileNotFoundError):
        rename(old_path, new_path)

def test_rename_destination_exists_overwrite(setup_environment):
    test_dir = setup_environment
    
    old_filename = "source.txt"
    new_filename = "target.txt"
    
    old_path = os.path.join(test_dir, old_filename)
    new_path = os.path.join(test_dir, new_filename)
    
    # Setup: Create both source and destination
    setup_file(test_dir, old_filename)
    setup_file(test_dir, new_filename) # Destination exists

    # Action
    rename(old_path, new_path)

    # Assertion: Source is gone, target still exists (and is now the renamed file)
    assert os.path.exists(new_path) is True
    assert os.path.exists(old_path) is False
    
    # Cleanup
    os.remove(new_path)

def test_rename_to_self(setup_environment):
    test_dir = setup_environment
    
    filename = "self_rename.txt"
    path = os.path.join(test_dir, filename)
    
    # Setup: Create the file
    setup_file(test_dir, filename)
    
    # Action: Rename to the exact same path
    rename(path, path)
    
    # Assertion: File still exists and is unchanged
    assert os.path.exists(path) is True
    
    # Cleanup
    os.remove(path)
