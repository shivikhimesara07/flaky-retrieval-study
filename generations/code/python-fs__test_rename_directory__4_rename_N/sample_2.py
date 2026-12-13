import os
import pytest
import shutil
from fs.fs import rename

@pytest.fixture
def setup_test_environment(tmp_path):
    """
    Sets up temporary files and directories for testing.
    Returns the tmp_path object.
    """
    # Create a file
    file_path = tmp_path / "old_file.txt"
    file_path.write_text("Hello world")

    # Create a directory
    dir_path = tmp_path / "old_dir"
    dir_path.mkdir()

    return {
        "tmp_path": tmp_path,
        "file_path": file_path,
        "dir_path": dir_path,
    }

def test_rename_success(setup_test_environment):
    """Tests successful renaming of a file."""
    env = setup_test_environment
    old_path = env["file_path"]
    new_path = env["tmp_path"] / "new_file.txt"

    # Act
    result = rename(old_path, new_path)

    # Assert
    assert os.path.exists(new_path)
    assert not os.path.exists(old_path)
    assert os.path.getsize(new_path) == os.path.getsize(old_path)

def test_rename_directory_success(setup_test_environment):
    """Tests successful renaming of a directory."""
    env = setup_test_environment
    old_path = env["dir_path"]
    new_path = env["tmp_path"] / "new_dir"

    # Check that the target directory doesn't exist initially
    assert not os.path.exists(new_path)

    # Act
    result = rename(old_path, new_path)

    # Assert
    assert os.path.exists(new_path)
    assert not os.path.exists(old_path)

def test_rename_old_path_does_not_exist(setup_test_environment):
    """Tests behavior when the old path does not exist."""
    env = setup_test_environment
    non_existent_path = env["tmp_path"] / "missing_file.txt"
    target_path = env["tmp_path"] / "target_file.txt"

    # os.rename raises FileNotFoundError or OSError depending on OS/situation,
    # but for a missing source, FileNotFoundError is typical on modern systems.
    with pytest.raises((FileNotFoundError, OSError)):
        rename(non_existent_path, target_path)

def test_rename_target_path_is_directory_and_source_is_file(setup_test_environment):
    """
    Tests scenario where we try to rename a file into an existing directory.
    (Note: os.rename typically only works if the target is a file, 
    or if the target is the directory itself during a move operation,
    but this test checks the standard os.rename behavior).
    """
    env = setup_test_environment
    old_file = env["file_path"]
    target_dir = env["dir_path"]
    
    # Attempting to rename a file into a directory usually fails 
    # unless the target is a specific file inside that directory.
    # We test the direct rename attempt:
    
    # If we try to rename 'file' to 'dir', os.rename will typically raise an OSError 
    # because the target path is a directory.
    with pytest.raises(OSError):
        rename(old_file, target_dir)


def test_rename_with_kwargs_is_passed_through(setup_test_environment):
    """
    Tests that any kwargs passed to rename are forwarded to os.rename.
    
    Note: os.rename does not natively accept extra keyword arguments, 
    so this test confirms the signature handling, and subsequent OS 
    exceptions would be propagated correctly.
    """
    env = setup_test_environment
    old_path = env["file_path"]
    new_path = env["tmp_path"] / "new_file_kwargs.txt"

    # We cannot reliably test the *effect* of kwargs since os.rename ignores them.
    # We test the happy path rename first, then ensure the call structure is maintained.
    
    # First, perform a successful rename to ensure the wrapper works
    rename(old_path, new_path)
    assert os.path.exists(new_path)
    
    # Now, test an invalid kwargs scenario (which should raise TypeError)
    with pytest.raises(TypeError):
        # Passing a non-standard keyword argument
        rename(env["file_path"], new_path, extra_arg=123)
