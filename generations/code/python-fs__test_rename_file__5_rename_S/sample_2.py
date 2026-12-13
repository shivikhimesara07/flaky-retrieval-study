import pytest
import os
import shutil
import fs
from fs.fs import rename
import os.path

# We use tmp_path to ensure tests are isolated and clean up automatically.

def test_rename_file_success(tmp_path):
    """
    Tests renaming an existing file to a new name.
    """
    # Setup: Create the initial file
    old_file = tmp_path / "source.txt"
    old_file.write_text("Content to be renamed.")
    assert os.path.exists(old_file)

    # Define the new path
    new_file = tmp_path / "target_name.txt"
    assert not os.path.exists(new_file)

    # Action
    rename(str(old_file), str(new_file))

    # Assertion
    assert os.path.exists(new_file)
    assert not os.path.exists(old_file)
    # Verify content preservation
    assert new_file.read_text() == "Content to be renamed."

def test_rename_directory_success(tmp_path):
    """
    Tests renaming an existing directory to a new name.
    """
    # Setup: Create the initial directory
    old_dir = tmp_path / "source_dir"
    old_dir.mkdir()
    # Add a file inside the directory to ensure it's not empty
    (old_dir / "test_file.txt").write_text("content")
    assert os.path.islink(old_dir) is False
    assert os.path.isdir(old_dir)

    # Define the new path
    new_dir = tmp_path / "target_dir"
    assert not os.path.exists(new_dir)

    # Action
    rename(str(old_dir), str(new_dir))

    # Assertion
    assert os.path.exists(new_dir)
    assert not os.path.exists(old_dir)
    assert os.path.isdir(new_dir)

def test_rename_source_not_found(tmp_path):
    """
    Tests that renaming fails if the source path does not exist.
    """
    # Setup: The old path is guaranteed not to exist.
    non_existent_path = tmp_path / "ghost_file.txt"

    # Action & Assertion
    # os.rename typically raises FileNotFoundError or OSError depending on OS/context
    with pytest.raises((FileNotFoundError, OSError)):
        rename(str(non_existent_path), str(tmp_path / "new_name.txt"))

def test_rename_target_exists_and_is_different_type_than_source(tmp_path):
    """
    Tests renaming a file onto an existing directory target.
    This generally fails as a file cannot overwrite a directory.
    """
    # Setup: Create a file (source) and a directory (target) in the same temp location
    old_file = tmp_path / "source.txt"
    old_file.write_text("file content")

    new_dir = tmp_path / "existing_dir"
    new_dir.mkdir()

    # Action & Assertion
    # On POSIX, os.rename(file, directory) usually raises OSError/FileExistsError
    with pytest.raises((OSError, FileExistsError)):
        rename(str(old_file), str(new_dir))

def test_rename_idempotent_self_rename(tmp_path):
    """
    Tests renaming a file to the exact same path (should succeed trivially).
    """
    # Setup
    p = tmp_path / "test_file.txt"
    p.write_text("Test content")

    # Action (The function signature forces us to use a distinct new path,
    # but we can test the underlying os.rename behavior by calling it with the same path
    # although this is redundant behaviorally, it confirms no error occurs.)
    try:
        # Since os.rename(a, a) is usually a NO-OP and doesn't error, we verify that it doesn't fail.
        result = rename(str(p), str(p))
        assert result is None
    except Exception as e:
        pytest.fail(f"Renaming a file to itself raised an unexpected exception: {e}")

    # Assertion
    assert os.path.exists(p)
    assert p.read_text() == "Test content"
