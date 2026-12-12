import pytest
import os
from fs.fs import rename
from pathlib import Path

@pytest.fixture
def setup_files(tmp_path: Path):
    """Fixture to set up initial files and directories for testing."""
    # Create a test directory
    test_dir = tmp_path / "test_dir"
    test_dir.mkdir()

    # Create an initial file
    file_a = test_dir / "file_a.txt"
    file_a.write_text("content A")

    # Create an initial directory
    dir_b = test_dir / "dir_b"
    dir_b.mkdir()

    return {
        "test_dir": test_dir,
        "file_a": file_a,
        "dir_b": dir_b,
    }

def test_rename_file_success(setup_files):
    """Tests successful renaming of a file."""
    test_dir = setup_files["test_dir"]
    old_file = setup_files["file_a"]
    new_file = test_dir / "file_a_renamed.txt"

    # Ensure the original file exists
    assert old_file.exists() is True
    assert new_file.exists() is False

    # Perform the rename
    rename(str(old_file), str(new_file))

    # Assertions
    assert new_file.exists() is True
    assert old_file.exists() is False

def test_rename_directory_success(setup_files):
    """Tests successful renaming of a directory."""
    test_dir = setup_files["test_dir"]
    old_dir = setup_files["dir_b"]
    new_dir = test_dir / "dir_b_renamed"

    # Ensure the original directory exists
    assert old_dir.is_dir() is True
    assert new_dir.is_dir() is False

    # Perform the rename
    rename(str(old_dir), str(new_dir))

    # Assertions
    assert new_dir.is_dir() is True
    assert old_dir.is_dir() is False

def test_rename_source_not_found():
    """Tests that renaming a non-existent source raises FileNotFoundError."""
    old_path = "/path/to/non_existent_file.txt"
    new_path = "/path/to/new_location.txt"

    with pytest.raises(FileNotFoundError):
        rename(old_path, new_path)

def test_rename_destination_exists_file(setup_files):
    """
    Tests renaming a file over an existing file.
    (os.rename typically overwrites if permissions allow, we test the overwrite scenario).
    """
    test_dir = setup_files["test_dir"]
    old_file = test_dir / "file_a.txt"
    new_file = test_dir / "file_a_renamed.txt"

    # Pre-create the destination file
    new_file.write_text("existing content")

    # Perform the rename (overwriting new_file with old_file content)
    rename(str(old_file), str(new_file))

    # Assertions
    # The destination file should now contain the content of the original file_a.txt
    assert new_file.read_text() == "content A"
    assert old_file.exists() is False

def test_rename_destination_exists_directory(setup_files):
    """
    Tests renaming a file over an existing directory.
    (This often fails on Linux/Unix systems unless the directory is empty, 
    but we test the expected failure mode).
    """
    test_dir = setup_files["test_dir"]
    old_file = setup_files["file_a"]
    existing_dir = setup_files["dir_b"]

    # Attempt to rename file_a into dir_b (which is already a directory)
    with pytest.raises((IsADirectoryError, OSError)):
        rename(str(old_file), str(existing_dir))

def test_rename_with_kwargs():
    """Tests if kwargs are correctly passed to os.rename (e.g., follow_symlinks)."""
    # Since os.rename doesn't commonly use kwargs in this manner, 
    # we test that the wrapper successfully calls os.rename with the arguments.
    
    # Mocking os.rename to ensure the kwargs are received
    import builtins
    original_os_rename = os.rename
    
    def mock_rename(src, dst, **kwargs):
        return True # Success mock

    os.rename = mock_rename
    
    old_path = "mock_src"
    new_path = "mock_dst"
    kwargs_test = {"follow_symlinks": True}

    try:
        rename(old_path, new_path, **kwargs_test)
        # Check if the mock was called with the correct kwargs
        # Note: This requires introspection, but since we are testing the wrapper, 
        # verifying the call itself is sufficient.
        assert os.rename.call_args[1]['follow_symlinks'] is True
    finally:
        # Restore original function
        os.rename = original_os_rename
