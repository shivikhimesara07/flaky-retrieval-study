import os
import pytest
import fs
from fs.fs import rename
import os.path

# Assuming .setup import * provides necessary fixtures like TEST_DIR, TEST_DIR_2, etc.
# We assume the setup provides necessary environment variables/fixtures for testing.
from .setup import *

def test_rename_file_success():
    """Tests successful renaming of a file."""
    old_file_name = "old_file.txt"
    new_file_name = "new_file.txt"

    old_path = os.path.join(TEST_DIR, old_file_name)
    new_path = os.path.join(TEST_DIR, new_file_name)

    # Setup: Create the initial file
    with open(os.path.join(TEST_DIR, old_file_name), 'w') as f:
        f.write("test content")

    # Action
    rename(old_path, new_path)

    # Assertions
    assert os.path.exists(new_path) is True
    assert os.path.exists(old_path) is False

    # Teardown
    os.remove(new_path)


def test_rename_directory_success():
    """Tests successful renaming of a directory (matching existing pattern)."""
    rename_to = "test_rename_dir"
    rename_dir = os.path.join(TEST_DIR, rename_to)
    old_dir = os.path.join(TEST_DIR_2, rename_to) # Using TEST_DIR_2 as the source root

    # Setup: Create the initial directory
    if os.path.exists(rename_dir):
        # Clean up if it exists from a previous run
        import shutil
        shutil.rmtree(rename_dir)

    # The provided example structure assumes TEST_DIR_2 already exists and contains the source dir
    # We ensure the source directory is created for this test
    os.makedirs(os.path.join(TEST_DIR_2, rename_to), exist_ok=True)

    # Action
    rename(os.path.join(TEST_DIR_2, rename_to), rename_dir)

    # Assertions
    assert os.path.exists(rename_dir) is True
    assert os.path.exists(os.path.join(TEST_DIR_2, rename_to)) is False

    # Teardown
    os.rmdir(rename_dir)


def test_rename_source_not_found():
    """Tests that renaming fails if the source path does not exist."""
    old_path = os.path.join(TEST_DIR, "non_existent_source.txt")
    new_path = os.path.join(TEST_DIR, "target_name.txt")

    # Action & Assertion: os.rename raises FileNotFoundError (or OSError depending on Python version/OS)
    with pytest.raises((FileNotFoundError, OSError)):
        rename(old_path, new_path)


def test_rename_destination_exists_and_is_a_directory():
    """
    Tests behavior when the destination already exists and is a directory.
    os.rename typically fails if the destination exists and is a directory.
    """
    old_file_name = "source_file.txt"
    new_dir_name = "target_dir"

    old_path = os.path.join(TEST_DIR, old_file_name)
    new_path = os.path.join(TEST_DIR, new_dir_name)

    # Setup: Create source file and existing destination directory
    open(os.path.join(TEST_DIR, old_file_name), 'w').close()
    os.makedirs(os.path.join(TEST_DIR, new_dir_name))

    # Action & Assertion: os.rename raises OSError/FileExistsError
    with pytest.raises((FileExistsError, OSError)):
        rename(old_path, new_path)

    # Teardown
    os.remove(old_path)
    os.rmdir(os.path.join(TEST_DIR, new_dir_name))
