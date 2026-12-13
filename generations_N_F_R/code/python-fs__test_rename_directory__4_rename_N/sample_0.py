import os
import tempfile
import shutil
import pytest
from fs.fs import rename

@pytest.fixture
def setup_temp_files():
    """Sets up a temporary directory and files for testing."""
    temp_dir = tempfile.mkdtemp()
    
    # File that will be renamed (the source)
    source_file_path = os.path.join(temp_dir, "source.txt")
    with open(source_file_path, 'w') as f:
        f.write("Test content")
    
    # File that will be used as a pre-existing target (for collision testing)
    target_collision_path = os.path.join(temp_dir, "target_collision.txt")
    with open(target_collision_path, 'w') as f:
        f.write("Collision content")
        
    yield temp_dir, source_file_path, target_collision_path

    # Teardown
    shutil.rmtree(temp_dir)


def test_rename_success_file_to_file(setup_temp_files):
    """Tests successful renaming of an existing file."""
    temp_dir, source_path, _ = setup_temp_files
    
    # Define the new path
    new_file_path = os.path.join(temp_dir, "renamed_file.txt")

    # Act
    result = rename(source_path, new_file_path)

    # Assert
    assert os.path.exists(new_file_path)
    assert not os.path.exists(source_path)
    # os.rename generally returns True (or None, depending on OS, but we check the state)
    assert result is not None


def test_rename_failure_source_does_not_exist(setup_temp_files):
    """Tests that renaming fails if the old path does not exist."""
    temp_dir, _, _ = setup_temp_files
    non_existent_path = os.path.join(temp_dir, "missing_file.txt")
    new_path = os.path.join(temp_dir, "new_name.txt")

    # Act & Assert
    # os.rename raises FileNotFoundError on Unix/Linux if the source is missing.
    # On Windows, it often raises OSError. We test for the common exception.
    with pytest.raises((FileNotFoundError, OSError)):
        rename(non_existent_path, new_path)


def test_rename_failure_target_collision(setup_temp_files):
    """
    Tests that renaming fails if the new path already exists (target collision).
    Note: Behavior of os.rename on collision varies by OS. We test for the
    most common failure mode (OSError/FileExistsError).
    """
    temp_dir, source_path, collision_target_path = setup_temp_files
    
    # We ensure the source exists and the target exists
    
    # Act & Assert
    # In most standard POSIX systems, os.rename will fail if the target exists
    # and is not a directory, raising an OSError.
    with pytest.raises((OSError, FileExistsError)):
        rename(source_path, collision_target_path)

def test_rename_file_to_directory_behavior(setup_temp_files):
    """
    Tests renaming a file into a directory (if the directory already exists).
    This usually involves moving the file into the directory structure.
    """
    temp_dir, source_path, _ = setup_temp_files
    
    # Create a subdirectory
    target_dir_name = "target_dir"
    target_dir_path = os.path.join(temp_dir, target_dir_name)
    os.makedirs(target_dir_path)
    
    # Rename the file to target_dir/source_file.txt
    new_file_path_in_dir = os.path.join(target_dir_path, "source_file.txt")
    
    # Act
    result = rename(source_path, new_file_path_in_dir)
    
    # Assert
    assert os.path.exists(new_file_path_in_dir)
    assert not os.path.exists(source_path)
    assert os.path.isdir(target_dir_path) # Ensure the directory structure is intact
    assert result is not None
