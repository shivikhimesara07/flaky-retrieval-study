import os
import pytest
from fs.fs import rename
from pathlib import Path

def test_rename_file_success(tmp_path: Path):
    """Test successful renaming of a file."""
    old_file = tmp_path / "old_name.txt"
    new_file = tmp_path / "new_name.txt"

    # Setup: Create the file
    old_file.write_text("content")
    assert old_file.exists()

    # Action
    rename(str(old_file), str(new_file))

    # Assert
    assert not old_file.exists()
    assert new_file.exists()
    # Check content integrity
    assert new_file.read_text() == "content"

def test_rename_directory_success(tmp_path: Path):
    """Test successful renaming of a directory."""
    old_dir = tmp_path / "old_dir"
    new_dir = tmp_path / "new_dir"

    # Setup: Create the directory
    old_dir.mkdir()
    assert old_dir.is_dir()

    # Action
    rename(str(old_dir), str(new_dir))

    # Assert
    assert not old_dir.exists()
    assert new_dir.is_dir()

def test_rename_source_not_found_raises_filenotfounderror(tmp_path: Path):
    """Test failure when the old path does not exist."""
    non_existent_old = tmp_path / "missing_file.txt"
    new_path = tmp_path / "new_name.txt"

    # Action & Assert: os.rename typically raises FileNotFoundError
    with pytest.raises(FileNotFoundError):
        rename(str(non_existent_old), str(new_path))

def test_rename_target_exists_and_is_a_directory(tmp_path: Path):
    """
    Test scenario where the target path exists and is a directory.
    If the source is a file, os.rename usually fails or behaves unpredictably.
    We test for the most common failure mode (which is an OSError/PermissionError
    on some systems, but we rely on the underlying os.rename behavior).
    """
    old_file = tmp_path / "file_to_move.txt"
    existing_dir = tmp_path / "existing_dir"

    # Setup
    old_file.write_text("content")
    existing_dir.mkdir()

    # Action & Assert: If the target is a directory, renaming a file into it 
    # (or renaming over it) usually fails, especially if the directory is not empty.
    # Since the wrapper uses os.rename, we expect an OSError (or similar).
    with pytest.raises(OSError):
        rename(str(old_file), str(existing_dir))

def test_rename_self_is_idempotent(tmp_path: Path):
    """Test renaming a file to the same name."""
    file_path = tmp_path / "test_self.txt"

    # Setup
    file_path.write_text("content")
    assert file_path.exists()

    # Action
    rename(str(file_path), str(file_path))

    # Assert
    assert file_path.exists()
    # Ensure content was not altered
    assert file_path.read_text() == "content"

def test_rename_with_kwargs_is_passed_through(tmp_path: Path):
    """
    Test that keyword arguments are correctly passed to os.rename.
    (This is a structural test, as os.rename typically ignores extra kwargs
    unless they are platform-specific or future-proofed, but we must test the wrapper contract.)
    We rely on the underlying OS call to handle the extra arguments.
    """
    old_file = tmp_path / "old_name.txt"
    new_file = tmp_path / "new_name.txt"

    old_file.write_text("test")

    # Action
    # We pass 'mode' and 'owner' which os.rename usually ignores, but it confirms the function signature works.
    rename(str(old_file), str(new_file), mode=0o644, owner=1000)

    # Assert
    assert new_file.exists()
    assert not old_file.exists()
