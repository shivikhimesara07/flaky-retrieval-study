import os
import pytest
from fs.fs import mkdir
import shutil
import tempfile

@pytest.fixture
def temp_dir():
    """Fixture to provide a temporary directory for tests."""
    fd, path = tempfile.mkdtemp()
    yield path
    shutil.rmtree(path)

def test_mkdir_basic_success(temp_dir):
    """Test successful creation of a single level directory."""
    dir_name = "test_dir"
    path = os.path.join(temp_dir, dir_name)

    assert not os.path.exists(path)
    mkdir(path)
    assert os.path.exists(path) is True
    assert os.path.isdir(path) is True

def test_mkdir_recursive_success(temp_dir):
    """Test successful creation of a deep directory structure."""
    dir_name = "a/b/c/d"
    path = os.path.join(temp_dir, dir_name)

    assert not os.path.exists(path)
    mkdir(path, recursive=True)
    assert os.path.exists(path) is True
    assert os.path.isdir(path) is True

def test_mkdir_non_recursive_success(temp_dir):
    """Test successful creation when the parent directory already exists."""
    parent_dir = os.path.join(temp_dir, "parent")
    mkdir(parent_dir) # Ensure parent exists
    
    dir_name = "child"
    path = os.path.join(parent_dir, dir_name)

    assert not os.path.exists(path)
    # Since parent exists, this should succeed
    mkdir(path, recursive=False)
    assert os.path.exists(path) is True

def test_mkdir_non_recursive_failure_missing_parent(temp_dir):
    """Test that mkdir fails if the parent path does not exist (non-recursive)."""
    # Path: temp_dir/missing_parent/child
    # We only create temp_dir, not missing_parent
    dir_name = "missing_parent/child"
    path = os.path.join(temp_dir, dir_name)
    
    # We expect os.mkdir to fail because the intermediate directory 'missing_parent' does not exist
    with pytest.raises(FileNotFoundError):
        mkdir(path, recursive=False)

def test_mkdir_file_collision_failure(temp_dir):
    """Test that mkdir fails if the target path is already a file."""
    dir_name = "target_collision"
    path = os.path.join(temp_dir, dir_name)
    
    # Create a file first
    with open(path, 'w') as f:
        f.write("this is a file")

    # Try to create it as a directory
    # os.mkdir/os.makedirs will raise FileExistsError if the path exists and is not a directory
    with pytest.raises(FileExistsError):
        mkdir(path)
