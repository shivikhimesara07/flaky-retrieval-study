import os
import shutil
import pytest
from fs.fs import rename

# --- Setup Fixtures (mimicking project structure) ---

@pytest.fixture(scope="module")
def temp_dir():
    """Creates a temporary directory for testing and cleans it up afterward."""
    temp = "temp_test_root"
    os.makedirs(temp, exist_ok=True)
    yield temp
    # Teardown
    if os.path.exists(temp):
        shutil.rmtree(temp)

# --- Test Cases ---

def test_rename_file_success(temp_dir):
    """Tests successful renaming of a file."""
    old_file = os.path.join(temp_dir, "source_file.txt")
    new_file = os.path.join(temp_dir, "target_file.txt")

    # Setup: Create the source file
    with open(old_file, 'w') as f:
        f.write("content")

    # Action
    rename(old_file, new_file)

    # Assertion
    assert os.path.exists(old_file) is False
    assert os.path.exists(new_file) is True

def test_rename_directory_success(temp_dir):
    """Tests successful renaming of a directory."""
    old_dir_name = "source_dir"
    new_dir_name = "target_dir"

    old_dir_path = os.path.join(temp_dir, old_dir_name)
    new_dir_path = os.path.join(temp_dir, new_dir_name)

    # Setup: Create the source directory
    os.makedirs(old_dir_path)
    # Create a file inside the directory to ensure it's not empty (though os.rename works on empty dirs)
    file_inside = os.path.join(old_dir_path, "file.txt")
    with open(file_inside, 'w') as f:
        f.write("test")

    # Action
    rename(old_dir_path, new_dir_path)

    # Assertion
    assert os.path.exists(old_dir_path) is False
    assert os.path.exists(new_dir_path) is True
    assert os.path.isdir(new_dir_path) is True

def test_rename_source_does_not_exist_raises_file_not_found(temp_dir):
    """Tests behavior when the source path does not exist."""
    old_path = os.path.join(temp_dir, "non_existent_source")
    new_path = os.path.join(temp_dir, "dummy_target")

    # We expect os.rename to raise FileNotFoundError (or OSError on some systems)
    with pytest.raises(FileNotFoundError):
        rename(old_path, new_path)

def test_rename_file_to_existing_directory(temp_dir):
    """
    Tests renaming a file when the target path is an existing directory.
    
    Note: os.rename behavior here is OS-dependent. On POSIX, it typically fails 
    if the target exists and is a directory. We test for the expected failure.
    """
    old_file = os.path.join(temp_dir, "source.txt")
    target_dir = os.path.join(temp_dir, "existing_dir")
    
    # Setup: Create the file and the target directory
    with open(old_file, 'w') as f:
        f.write("data")
    os.makedirs(target_dir)

    # Action & Assertion: This operation usually fails because os.rename does not 
    # move a file *into* a directory path; it renames the file *to* the path.
    # We assert that the source still exists and the target directory is unchanged.
    # If the underlying OS supports this (which is rare for `os.rename`), the test might pass.
    # For robustness, we catch the expected OS error (often OSError/FileExistsError).
    with pytest.raises((OSError, FileExistsError)):
        rename(old_file, target_dir)

    # Post-check: Ensure the source file still exists
    assert os.path.exists(old_file) is True
    assert os.path.isdir(target_dir) is True
