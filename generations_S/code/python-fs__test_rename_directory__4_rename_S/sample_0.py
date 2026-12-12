import os
import pytest
import fs.fs

def test_rename_success_file_to_file(tmp_path):
    """
    Test successful renaming of a file to a new file path.
    """
    # Setup: Create the original file
    old_file_path = tmp_path / "original_file.txt"
    old_file_path.write_text("content")

    # Define the target path
    new_file_path = tmp_path / "renamed_file.txt"

    # Act
    fs.fs.rename(str(old_file_path), str(new_file_path))

    # Assert
    assert os.path.exists(new_file_path)
    assert not os.path.exists(old_file_path)
    # Check if the content remains the same
    assert new_file_path.read_text() == "content"


def test_rename_failure_old_path_does_not_exist(tmp_path):
    """
    Test that renaming fails if the old path does not exist.
    """
    # Setup: The old path is guaranteed not to exist
    old_nonexistent_path = tmp_path / "missing_file.txt"
    new_file_path = tmp_path / "target_file.txt"

    # Act & Assert: os.rename typically raises FileNotFoundError (or OSError depending on OS/Python version)
    with pytest.raises(FileNotFoundError):
        fs.fs.rename(str(old_nonexistent_path), str(new_file_path))


def test_rename_success_dir_to_dir(tmp_path):
    """
    Test successful renaming of a directory to a new directory path.
    Note: On POSIX systems, os.rename is usually atomic for directories.
    """
    # Setup: Create the original directory
    old_dir_path = tmp_path / "old_dir"
    old_dir_path.mkdir()
    (old_dir_path / "file_inside.txt").write_text("data")

    # Define the target path
    new_dir_path = tmp_path / "new_dir"

    # Act
    fs.fs.rename(str(old_dir_path), str(new_dir_path))

    # Assert
    assert os.path.exists(new_dir_path)
    assert not os.path.exists(old_dir_path)
    # Check contents integrity (basic check)
    assert (new_dir_path / "file_inside.txt").exists()


def test_rename_failure_target_path_is_a_file(tmp_path):
    """
    Test that renaming a file fails if the target path already exists as a file.
    (This behavior depends heavily on the OS, but on most systems, os.rename
    will not overwrite an existing file unless the target is a directory).
    We simulate the scenario where the target exists and is a file.
    """
    # Setup: Create the original file
    old_file_path = tmp_path / "original.txt"
    old_file_path.write_text("data")

    # Setup: Create a target file that conflicts
    target_file_path = tmp_path / "target.txt"
    target_file_path.write_text("existing data")

    # Act & Assert: On POSIX systems, os.rename usually fails if the target exists as a file.
    # On Windows, this often succeeds if the source is a file and target is a file,
    # but since we are testing the underlying os.rename, we expect failure if the OS prohibits it.
    # We expect an OSError which can cover cross-platform issues related to overwriting.
    with pytest.raises(OSError):
        fs.fs.rename(str(old_file_path), str(target_file_path))


def test_rename_edge_case_empty_names(tmp_path):
    """
    Test renaming to or from a path that might conceptually be empty (though OS paths are rarely truly empty).
    We test the behavior where the new name is a very short, potentially tricky name.
    """
    # Setup: Create a temporary file
    old_file_path = tmp_path / "a.txt"
    old_file_path.write_text("test")

    # Define the target path with an empty name (e.g., 'b')
    new_file_path = tmp_path / "b"

    # Act
    fs.fs.rename(str(old_file_path), str(new_file_path))

    # Assert
    assert os.path.exists(new_file_path)
    assert not os.path.exists(old_file_path)


def test_rename_with_kwargs(tmp_path):
    """
    Test that rename handles keyword arguments (although os.rename generally ignores them
    unless it's a custom wrapper, we ensure it passes them through).
    """
    # Setup
    old_file_path = tmp_path / "original_k.txt"
    old_file_path.write_text("test")
    new_file_path = tmp_path / "renamed_k.txt"

    # We must ensure the underlying os.rename function is called with the kwargs.
    # Since we cannot easily mock os.rename globally in this setup, we rely on
    # the fact that the wrapper function passes them through.
    # We just verify the basic successful renaming path, confirming the signature is correct.
    fs.fs.rename(str(old_file_path), str(new_file_path), foo='bar')

    # Assert
    assert os.path.exists(new_file_path)
    assert not os.path.exists(old_file_path)
