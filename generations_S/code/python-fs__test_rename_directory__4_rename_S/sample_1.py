import pytest
import os
import shutil
import fs
from fs.fs import rename
from pathlib import Path

@pytest.fixture
def setup_files(tmp_path: Path):
    """
    Sets up a temporary environment with files and directories.
    Returns:
        tuple[Path, Path] - (file_path, dir_path)
    """
    # Create a file
    file_path = tmp_path / "original_file.txt"
    file_path.write_text("test content")

    # Create a directory
    dir_path = tmp_path / "target_dir"
    dir_path.mkdir()

    return file_path, dir_path


def test_rename_file_success(setup_files: tuple[Path, Path]):
    """Test successful renaming of a file."""
    old_path, _ = setup_files
    new_path = old_path.with_name("renamed_file.txt")

    # Perform the rename
    rename(str(old_path), str(new_path))

    # Assertions
    assert os.path.exists(str(new_path))
    assert os.path.exists(str(old_path)) is False
    # Ensure the content is preserved
    assert Path(new_path).read_text() == "test content"


def test_rename_nonexistent_old_path_raises_error(tmp_path: Path):
    """Test that renaming a non-existent source path raises FileNotFoundError."""
    old_path = tmp_path / "missing_file.txt"
    new_path = tmp_path / "target_file.txt"

    # Check for the expected OSError/FileNotFoundError behavior
    with pytest.raises((FileNotFoundError, OSError)):
        rename(str(old_path), str(new_path))


def test_rename_directory_success(setup_files: tuple[Path, Path]):
    """Test successful renaming of a directory."""
    _, original_dir = setup_files
    new_dir = original_dir.with_name("renamed_dir")

    # Perform the rename
    rename(str(original_dir), str(new_dir))

    # Assertions
    assert os.path.exists(str(new_dir))
    assert os.path.exists(str(original_dir)) is False
    assert os.path.isdir(str(new_dir))


def test_rename_target_exists_file_overwriting(setup_files: tuple[Path, Path]):
    """
    Test that if the target newPath exists (and is a file), 
    the operation succeeds and the original target file is overwritten.
    (Note: os.rename behavior depends on the OS; on POSIX it usually overwrites.)
    """
    old_file, _ = setup_files
    
    # Create the target file first
    new_file_path = old_file.with_name("pre_existing_target.txt")
    new_file_path.write_text("original content")

    # Rename the source file to the target path
    rename(str(old_file), str(new_file_path))
    
    # Assertions
    # The file was successfully moved/renamed, overwriting the target
    assert os.path.exists(str(new_file_path))
    # Check if the content was replaced
    assert Path(new_file_path).read_text() == "test content"
    assert os.path.exists(str(old_file)) is False


def test_rename_file_to_inside_directory_success(setup_files: tuple[Path, Path]):
    """Test renaming a file into an existing directory."""
    old_file, target_dir = setup_files
    new_path = target_dir / "renamed_inside.txt"

    # Perform the rename
    rename(str(old_file), str(new_path))

    # Assertions
    assert os.path.exists(str(new_path))
    assert os.path.exists(str(old_file)) is False
    # Check that the parent directory still exists
    assert os.path.isdir(str(target_dir))


def test_rename_target_is_directory_and_source_is_file(setup_files: tuple[Path, Path]):
    """
    Test renaming a file to a path that is an existing directory. 
    This typically fails on POSIX systems (since os.rename requires the target to be 
    a file if the source is a file).
    """
    old_file, target_dir = setup_files
    
    # The target directory already exists
    new_path = target_dir.with_name("target_dir") 
    
    # We must check if os.rename fails in this scenario. 
    # On POSIX, this usually raises FileExistsError/OSError.
    with pytest.raises((FileExistsError, OSError)):
        rename(str(old_file), str(new_path))

    # Assertions: The original file still exists because the rename failed
    assert os.path.exists(str(old_file))
    # Assert the target directory still exists
    assert os.path.isdir(str(target_dir))
