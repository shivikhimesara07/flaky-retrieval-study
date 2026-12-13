import os
import fs
import pytest
import shutil
from fs.fs import rename # The function under test

# NOTE: In a real project, the setup imports (like TEST_DIR, TEST_FILE)
# would come from a dedicated setup file. For this exercise, we assume
# a temporary directory setup is available or we create one.

@pytest.fixture(scope="module")
def temp_dir():
    """Fixture to create a temporary directory for testing."""
    temp_path = "test_temp_dir"
    os.makedirs(temp_path, exist_ok=True)
    yield temp_path
    # Teardown
    shutil.rmtree(temp_path)

@pytest.fixture
def setup_files(temp_dir):
    """Fixture to create a source file and a potential destination directory."""
    source_file = os.path.join(temp_dir, "source.txt")
    dest_dir = os.path.join(temp_dir, "target_dir")

    # Create source file
    with open(source_file, "w") as f:
        f.write("content")

    # Create target directory
    os.makedirs(dest_dir, exist_ok=True)

    return source_file, dest_dir

def test_rename_successful(setup_files):
    """Tests successful renaming of a file to a new path."""
    source_file, _ = setup_files
    new_file_path = os.path.join(os.path.dirname(source_file), "renamed_file.txt")

    # 1. Check initial state
    assert os.path.exists(source_file)
    assert not os.path.exists(new_file_path)

    # 2. Perform rename
    result = rename(source_file, new_file_path)

    # 3. Assert final state
    # os.rename returns None on success
    assert result is None
    assert os.path.exists(new_file_path)
    assert not os.path.exists(source_file)

def test_rename_source_not_found():
    """Tests that rename raises an appropriate error when the source file does not exist."""
    non_existent_file = "definitely_does_not_exist.txt"
    new_path = "dummy_new_path.txt"

    # On POSIX systems, os.rename raises FileNotFoundError
    # On Windows, it often raises OSError
    with pytest.raises((FileNotFoundError, OSError)):
        rename(non_existent_file, new_path)

def test_rename_overwriting_existing_file(setup_files):
    """Tests renaming a source file when the destination already exists."""
    source_file, temp_dir = setup_files
    
    # Create the destination file first
    existing_file_path = os.path.join(temp_dir, "existing.txt")
    with open(existing_file_path, "w") as f:
        f.write("I am the existing file.")

    # Perform the rename (which should overwrite existing_file_path)
    result = rename(source_file, existing_file_path)

    # Assertions
    assert result is None
    assert os.path.exists(existing_file_path)
    assert not os.path.exists(source_file)

def test_rename_to_directory_failure(setup_files):
    """Tests that rename fails if the destination is a directory and not a file."""
    source_file, target_dir = setup_files
    
    # Note: os.rename behavior when renaming a file into a directory 
    # (e.g., source.txt -> target_dir/source.txt) is OS dependent. 
    # If the destination is just the directory path, it generally fails.
    
    # We test the case where the destination path *is* the directory itself.
    # This usually results in an OSError or FileExistsError depending on the OS/context.
    with pytest.raises(OSError):
        # This specific case (renaming a file *to* a directory) is often tricky
        # but should fail if the directory is not empty, or if the OS prevents it.
        rename(source_file, target_dir)

def test_rename_no_op_success(setup_files):
    """Tests renaming a file to itself (should succeed harmlessly)."""
    source_file, _ = setup_files
    
    # We are renaming the file to the exact same path
    result = rename(source_file, source_file)

    assert result is None
    assert os.path.exists(source_file)
