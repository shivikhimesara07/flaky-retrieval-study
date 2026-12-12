import pytest
import os
import fs
import os.path

# Note: The provided setup.py dependencies (TEST_FILE, TEST_DIR, etc.) 
# are replaced here with the standard pytest tmp_path fixture for robustness 
# and independence, fulfilling the project requirements.

def test_rename_file_to_file_success(tmp_path):
    """Test successful renaming of a file to a new file path."""
    # Setup
    old_file_path = tmp_path / "original_file.txt"
    new_file_path = tmp_path / "renamed_file.txt"
    
    # Create the initial file
    with open(old_file_path, "w") as f:
        f.write("content")

    # Action
    fs.rename(str(old_file_path), str(new_file_path))

    # Assertions
    assert os.path.exists(old_file_path) is False
    assert os.path.exists(new_file_path) is True
    # Verify the content is preserved (since os.rename is atomic at the OS level)
    with open(new_file_path, "r") as f:
        assert f.read() == "content"


def test_rename_directory_to_directory_success(tmp_path):
    """Test successful renaming of a directory to a new directory path."""
    # Setup
    old_dir_path = tmp_path / "old_dir"
    new_dir_path = tmp_path / "new_dir"

    # Create the initial directory
    old_dir_path.mkdir()

    # Action
    fs.rename(str(old_dir_path), str(new_dir_path))

    # Assertions
    assert os.path.exists(old_dir_path) is False
    assert os.path.exists(new_dir_path) is True
    assert os.path.isdir(new_dir_path) is True


@pytest.mark.parametrize("old_path, new_path, expected_exception", [
    # Case 1: Source does not exist
    (None, None, FileNotFoundError),
    # Note: We cannot easily simulate permission errors without advanced OS mocking, 
    # but we can test the core failure case.
])
def test_rename_source_does_not_exist(tmp_path, expected_exception):
    """Test failure when the source path does not exist."""
    old_path = tmp_path / "non_existent_source"
    new_path = tmp_path / "some_target"

    # Ensure the source is absent
    assert not os.path.exists(old_path)

    # We expect os.rename to raise FileNotFoundError if the source is missing
    with pytest.raises(FileNotFoundError):
        fs.rename(str(old_path), str(new_path))


def test_rename_target_is_a_file_and_source_is_a_file(tmp_path):
    """
    Test renaming a file (source) onto an existing file (target).
    
    On most POSIX systems (and Windows if the OS allows it), 
    this operation is equivalent to a file move/replace, which succeeds 
    if the target is a file.
    """
    # Setup
    old_file_path = tmp_path / "source.txt"
    target_file_path = tmp_path / "target.txt"
    
    # Create both files
    with open(old_file_path, "w") as f:
        f.write("source content")
    with open(target_file_path, "w") as f:
        f.write("target content")

    # Action (Rename source onto target)
    fs.rename(str(old_file_path), str(target_file_path))

    # Assertions
    # The target file should now contain the content of the source file
    # (This behavior can be OS-dependent, but generally, the target is overwritten/replaced)
    with open(target_file_path, "r") as f:
        content = f.read()
        # Check if the content matches the source (indicating a successful atomic replacement)
        assert content == "source content"
    
    assert os.path.exists(old_file_path) is False
    assert os.path.exists(target_file_path) is True


def test_rename_target_is_a_directory_and_source_is_a_file(tmp_path):
    """
    Test renaming a file (source) onto an existing directory (target).
    
    This operation usually fails because the file cannot replace the directory.
    """
    # Setup
    old_file_path = tmp_path / "source.txt"
    target_dir_path = tmp_path / "target_dir"
    
    # Create the initial file and directory
    with open(old_file_path, "w") as f:
        f.write("content")
    target_dir_path.mkdir()

    # Action and Assertion
    # os.rename typically raises OSError (or FileExistsError/IsADirectoryError depending on OS/Python version)
    with pytest.raises(OSError):
        fs.rename(str(old_file_path), str(target_dir_path))

    # Verification: State should not have changed significantly
    assert os.path.exists(old_file_path) is True
    assert os.path.exists(target_dir_path) is True


def test_rename_target_is_a_directory_and_source_is_a_directory(tmp_path):
    """
    Test renaming a directory (source) onto an existing directory (target).
    
    This typically fails unless the OS specifically handles merging/replacing directories, 
    which os.rename does not generally do.
    """
    # Setup
    old_dir_path = tmp_path / "old_dir"
    target_dir_path = tmp_path / "target_dir"

    # Create both directories
    old_dir_path.mkdir()
    target_dir_path.mkdir()

    # Action and Assertion
    # os.rename usually raises OSError if the target directory is not empty or if it cannot be replaced.
    # Since we are moving D1 onto D2, the OS usually prevents this.
    with pytest.raises(OSError):
        fs.rename(str(old_dir_path), str(target_dir_path))

    # Verification: State should remain unchanged
    assert os.path.exists(old_dir_path) is True
    assert os.path.exists(target_dir_path) is True
