import os
import shutil
import pytest
import fs
from fs.fs import rename

# Assuming TEST_DIR is defined in the testing environment setup
# We will use a local temporary directory for robust testing

@pytest.fixture
def setup_test_environment(tmp_path):
    """Sets up temporary files and directories."""
    test_dir = str(tmp_path)
    
    # Create a test file
    file_path = os.path.join(test_dir, "source_file.txt")
    with open(file_path, "w") as f:
        f.write("content")
    
    # Create a test directory
    dir_name = "source_dir"
    dir_path = os.path.join(test_dir, dir_name)
    os.makedirs(dir_path)
    
    return {
        "test_dir": test_dir,
        "file_path": file_path,
        "dir_path": dir_path,
    }

@pytest.fixture
def cleanup(setup_test_environment):
    """Ensures cleanup happens after tests."""
    yield setup_test_environment
    # Cleanup is handled by tmp_path, but we can ensure the structure is gone.

def test_rename_file_success(setup_test_environment):
    """Tests successful renaming of a file."""
    test_dir = setup_test_environment["test_dir"]
    old_file_path = setup_test_environment["file_path"]
    new_file_path = os.path.join(test_dir, "renamed_file.txt")

    # 1. Check initial state
    assert os.path.exists(old_file_path)
    assert not os.path.exists(new_file_path)

    # 2. Perform rename
    rename(old_file_path, new_file_path)

    # 3. Check final state
    assert os.path.exists(new_file_path)
    assert not os.path.exists(old_file_path)

def test_rename_directory_success(setup_test_environment):
    """Tests successful renaming of a directory."""
    test_dir = setup_test_environment["test_dir"]
    old_dir_path = setup_test_environment["dir_path"]
    new_dir_path = os.path.join(test_dir, "renamed_dir")

    # 1. Check initial state
    assert os.path.isdir(old_dir_path)
    assert not os.path.exists(new_dir_path)

    # 2. Perform rename
    rename(old_dir_path, new_dir_path)

    # 3. Check final state
    assert os.path.isdir(new_dir_path)
    assert not os.path.exists(old_dir_path)

def test_rename_non_existent_source_raises_file_not_found(setup_test_environment):
    """Tests that renaming a non-existent file/directory raises an exception."""
    test_dir = setup_test_environment["test_dir"]
    
    # Use a path that definitely doesn't exist
    old_path = os.path.join(test_dir, "i_do_not_exist.tmp")
    new_path = os.path.join(test_dir, "target.tmp")

    # os.rename raises FileNotFoundError or OSError on some systems if the source doesn't exist
    # We test for the expected OSError behavior which is common across platforms for this scenario
    with pytest.raises((FileNotFoundError, OSError)):
        rename(old_path, new_path)

def test_rename_target_already_exists_file_source_is_directory(setup_test_environment):
    """
    Tests renaming a directory to a location where a file already exists.
    
    Note: os.rename behavior here is system-dependent. On POSIX, it usually fails. 
    On Windows, it might overwrite. We test for the POSIX failure behavior (which is safer).
    """
    test_dir = setup_test_environment["test_dir"]
    
    # Setup: Create a source directory and a target file
    source_dir = os.path.join(test_dir, "source_dir")
    target_file = os.path.join(test_dir, "target_file.txt")
    
    os.makedirs(source_dir)
    with open(target_file, "w") as f:
        f.write("content")

    # Check initial state
    assert os.path.isdir(source_dir)
    assert os.path.exists(target_file)

    # The behavior is typically to raise an OSError (or similar conflict error)
    # because you cannot rename a directory *onto* a file.
    with pytest.raises(OSError):
        rename(source_dir, target_file)

def test_rename_file_to_file_when_target_is_same(setup_test_environment):
    """Tests renaming a file to itself (should succeed as a no-op)."""
    test_dir = setup_test_environment["test_dir"]
    file_path = os.path.join(test_dir, "file_a.txt")
    
    # Setup: Create file_a.txt
    with open(file_path, "w") as f:
        f.write("test")

    # Perform rename
    rename(file_path, file_path)

    # Check state (it still exists)
    assert os.path.exists(file_path)
