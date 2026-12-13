import os
import tempfile
import shutil
import pytest
from fs.fs import rename

@pytest.fixture
def setup_temp_file():
    """Fixture to create a temporary file."""
    temp_file = tempfile.NamedTemporaryFile(delete=False)
    file_path = temp_file.name
    temp_file.write("test content")
    temp_file.close()
    return file_path

@pytest.fixture
def setup_temp_dir():
    """Fixture to create a temporary directory."""
    temp_dir = tempfile.mkdtemp()
    return temp_dir

def test_rename_success_file(setup_temp_file):
    """Test successful renaming of a file."""
    old_path = setup_temp_file
    new_path = os.path.join(tempfile.gettempdir(), "renamed_file_test.txt")
    
    # Ensure new path doesn't exist initially
    if os.path.exists(new_path):
        os.remove(new_path)

    # Perform the rename
    result = rename(old_path, new_path)
    
    # Assertions
    assert os.path.exists(new_path)
    assert not os.path.exists(old_path)
    assert result is None # os.rename returns None

def test_rename_success_directory(setup_temp_dir):
    """Test successful renaming of a directory."""
    old_dir = setup_temp_dir
    new_dir = os.path.join(tempfile.gettempdir(), "renamed_dir_test")
    
    # Perform the rename
    result = rename(old_dir, new_dir)
    
    # Assertions
    assert os.path.isdir(new_dir)
    assert not os.path.exists(old_dir)
    assert result is None

def test_rename_source_not_found():
    """Test behavior when the source path does not exist."""
    non_existent_path = "/this/path/does/not/exist_abc123"
    new_path = "/tmp/target.txt"
    
    # os.rename raises FileNotFoundError if the source is missing on most systems
    with pytest.raises(FileNotFoundError):
        rename(non_existent_path, new_path)

def test_rename_destination_exists_overwrite(setup_temp_file):
    """Test renaming a file to a path where the destination already exists."""
    old_path = setup_temp_file
    
    # Create the destination file first
    new_path = os.path.join(tempfile.gettempdir(), "target_existing.txt")
    with open(new_path, "w") as f:
        f.write("original content")
    
    # Perform the rename
    result = rename(old_path, new_path)
    
    # Assertions
    # The operation succeeds (os.rename generally overwrites on POSIX systems)
    assert os.path.exists(new_path)
    assert not os.path.exists(old_path)
    assert result is None
    
    # Note: We cannot reliably check the content of new_path here as os.rename 
    # doesn't modify content, it just moves/renames the file over the existing one.
    # We primarily test that the operation completes without error.


@pytest.mark.skipif(os.name == 'nt', reason="Requires specific permissions setup")
def test_rename_permission_denied(setup_temp_file):
    """Test behavior when the rename operation is restricted by permissions."""
    old_path = setup_temp_file
    
    # Create a target path that we assume we cannot write to (e.g., root directory)
    # This test is hard to make universally reliable, so we test the error mechanism
    # by trying to rename into a path that is likely restricted.
    new_path = "/root/restricted_target.txt" 
    
    # Note: This test relies on OS behavior and might require elevated privileges
    # to set up the environment correctly. We expect an OSError (Permission denied).
    with pytest.raises(OSError):
        rename(old_path, new_path)
