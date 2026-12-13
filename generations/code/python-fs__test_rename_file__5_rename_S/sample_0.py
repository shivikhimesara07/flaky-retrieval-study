import pytest
import os
import fs
from typing import Any

# Note: Since the function is a simple wrapper, we test the behavior it exposes
# which is identical to os.rename.

def test_rename_successful_file_to_file(tmp_path):
    """Test successful renaming of a file."""
    old_file = tmp_path / "old_file.txt"
    new_file = tmp_path / "new_file.txt"

    # Setup: Create the original file
    old_file.write_text("content")

    # Action
    fs.rename(str(old_file), str(new_file))

    # Assertions
    assert os.path.exists(old_file) is False
    assert os.path.exists(new_file) is True
    assert os.path.getsize(new_file) == 6  # size of "content"

def test_rename_successful_directory_to_directory(tmp_path):
    """
    Test renaming a directory. Note: os.rename behavior on directories is OS dependent.
    On most modern Unix/Windows systems, os.rename is often used to move directories,
    which is equivalent to renaming.
    """
    old_dir = tmp_path / "old_dir"
    new_dir = tmp_path / "new_dir"

    # Setup: Create the original directory
    old_dir.mkdir()
    (old_dir / "file_inside.txt").write_text("data")

    # Action
    fs.rename(str(old_dir), str(new_dir))

    # Assertions
    assert os.path.exists(old_dir) is False
    assert os.path.exists(new_dir) is True
    assert os.path.isdir(new_dir) is True
    assert os.path.exists(new_dir / "file_inside.txt") is True

def test_rename_source_not_found(tmp_path):
    """Test case where the source path does not exist."""
    old_path = tmp_path / "non_existent_source"
    new_path = tmp_path / "target"

    # Setup: Ensure the source is missing
    assert not os.path.exists(old_path)

    # Action & Assertion: os.rename should raise FileNotFoundError (or OSError depending on OS/Python version)
    with pytest.raises(FileNotFoundError):
        fs.rename(str(old_path), str(new_path))

def test_rename_destination_exists_but_is_not_empty(tmp_path):
    """
    Test case where the destination path exists and is a directory, but
    os.rename might fail if the OS prevents overwriting a non-empty directory
    with a file, or if it fails to move a file into an existing directory.

    We test the specific case where the target is a directory, and the source is a file.
    On POSIX systems, os.rename(file, directory) typically fails unless the directory is empty
    and the file is moved inside it (which is usually a move operation, not a rename).
    We test for the expected OS error.
    """
    old_file = tmp_path / "source_file.txt"
    new_dir = tmp_path / "existing_target_dir"

    # Setup: Create the source file
    old_file.write_text("data")

    # Setup: Create the target directory (which is not empty)
    new_dir.mkdir()
    (new_dir / "existing_file.txt").write_text("dummy")

    # Action & Assertion: This operation (File -> Existing Directory) usually fails
    # because os.rename typically requires the target to not exist if the source is a file.
    with pytest.raises(OSError):
        fs.rename(str(old_file), str(new_dir))

def test_rename_file_to_itself(tmp_path):
    """Test renaming a file to the exact same path (should be idempotent/safe)."""
    file_path = tmp_path / "test_file.txt"

    # Setup: Create the file
    file_path.write_text("data")
    assert os.path.exists(file_path) is True

    # Action
    fs.rename(str(file_path), str(file_path))

    # Assertion: State should be unchanged
    assert os.path.exists(file_path) is True
    assert os.path.getsize(file_path) == 4
