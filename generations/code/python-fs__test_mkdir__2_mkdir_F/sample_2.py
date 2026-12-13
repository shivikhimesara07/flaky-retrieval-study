import os
import shutil
import pytest
from fs.fs import mkdir

# Assuming TEST_DIR is defined and points to a temporary directory
# in the testing environment (as implied by the example)

def setup_test_dir():
    """Setup function to ensure a clean directory structure for tests."""
    test_dir = os.path.join("temp_test_dir", "fs_tests")
    os.makedirs(test_dir, exist_ok=True)
    return test_dir

@pytest.fixture(scope="module")
def test_root_dir():
    """Provides a temporary root directory for tests."""
    root = setup_test_dir()
    yield root
    # Teardown
    shutil.rmtree(root)

def test_mkdir_basic_creation(test_root_dir):
    """Test mkdir creates a single directory successfully."""
    dir_name = "single_dir"
    path = os.path.join(test_root_dir, dir_name)

    # Ensure it doesn't exist before the test
    if os.path.exists(path):
        shutil.rmtree(path)

    # ACT
    mkdir(path)

    # ASSERT
    assert os.path.isdir(path)
    assert os.path.exists(path)

def test_mkdir_recursive_creation(test_root_dir):
    """Test mkdir creates nested directories successfully."""
    dir_name = "level1/level2/level3"
    path = os.path.join(test_root_dir, dir_name)

    # Ensure it doesn't exist before the test
    if os.path.exists(path):
        shutil.rmtree(path)

    # ACT
    mkdir(path, recursive=True)

    # ASSERT
    assert os.path.isdir(path)
    assert os.path.exists(path)

def test_mkdir_non_recursive_failure(test_root_dir):
    """Test mkdir fails if parent directories do not exist (non-recursive call)."""
    # We are trying to create 'a/b' but 'a' doesn't exist
    non_existent_parent = "non_existent_parent"
    target_dir = "target_dir"
    path = os.path.join(test_root_dir, non_existent_parent, target_dir)

    # Ensure the parent doesn't exist
    os.makedirs(os.path.join(test_root_dir, non_existent_parent), exist_ok=False)
    
    # ACT & ASSERT
    # os.mkdir on a non-existent parent will raise FileExistsError (or similar depending on OS/Python version)
    with pytest.raises(OSError):
        mkdir(path, recursive=False)

def test_mkdir_race_condition_handling(test_root_dir):
    """Test mkdir handles the case where the directory already exists."""
    dir_name = "already_exists"
    path = os.path.join(test_root_dir, dir_name)

    # SETUP: Create the directory manually first
    os.mkdir(path)
    
    # ACT & ASSERT
    # Both os.mkdir and os.makedirs will raise FileExistsError if the directory exists.
    with pytest.raises(FileExistsError):
        mkdir(path)
    
    # Cleanup the created directory
    os.rmdir(path)


def test_mkdir_path_not_a_directory(test_root_dir):
    """Test mkdir fails if the target path is an existing file."""
    file_name = "target_file.txt"
    path = os.path.join(test_root_dir, file_name)
    
    # SETUP: Create a file at the target path
    with open(path, 'w') as f:
        f.write("test content")

    # ACT & ASSERT
    with pytest.raises(OSError):
        mkdir(path)
    
    # Cleanup the file
    os.remove(path)
