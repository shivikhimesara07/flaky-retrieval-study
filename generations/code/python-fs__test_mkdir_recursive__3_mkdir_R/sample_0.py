import os
import pytest
from fs.fs import mkdir
import shutil

# --- Fixtures Setup ---
# In a real project, TEST_DIR would be provided by setup.py or similar.
# We define a temporary directory structure here for self-containment.
@pytest.fixture(scope="module")
def temp_test_dir(tmp_path_factory):
    # tmp_path_factory yields a temporary directory path
    test_dir = tmp_path_factory.mktemp("test_fs")
    return str(test_dir)

# --- Test Cases ---

def test_mkdir_single_directory_success(temp_test_dir):
    """Tests creation of a single directory successfully."""
    dir_name = "simple_dir"
    path = os.path.join(temp_test_dir, dir_name)

    assert not os.path.exists(path)
    
    mkdir(path)
    
    assert os.path.exists(path) is True
    assert os.path.isdir(path) is True


def test_mkdir_nested_directories_success(temp_test_dir):
    """Tests creation of nested directories recursively."""
    dir_name = "foo/bar/baz"
    path = os.path.join(temp_test_dir, dir_name)

    assert not os.path.exists(path)
    
    # Default behavior is recursive=True
    mkdir(path)
    
    assert os.path.exists(path) is True
    assert os.path.isdir(path) is True


def test_mkdir_nested_directories_fail_non_recursive(temp_test_dir):
    """
    Tests failure when trying to create nested directories without
    the 'recursive=True' flag, and the parent does not exist.
    """
    # Setup: Create the parent, but not the sub-parent
    parent_dir = "foo"
    parent_path = os.path.join(temp_test_dir, parent_dir)
    mkdir(parent_path)
    
    # Attempt to create 'foo/bar' without 'foo' existing (if we assume
    # the path structure implies the parent 'foo' is missing, which is
    # difficult to simulate perfectly, so we test the specific path structure).
    
    # We test the case where we try to create 'a/b' but 'a' doesn't exist.
    
    dir_name = "nonexistent_parent/child"
    path = os.path.join(temp_test_dir, dir_name)
    
    # Ensure the immediate parent is gone (if we were testing 'a' doesn't exist)
    # Since we cannot reliably force the parent to be missing if we are in
    # the temporary directory root, we rely on the OS raising the error
    # when os.mkdir is called.
    
    # If the parent directory structure does not exist, os.mkdir should fail
    with pytest.raises(FileNotFoundError):
        # Note: This relies on the fact that os.mkdir is used when recursive=False
        # and the parent path structure is incomplete.
        mkdir(path, recursive=False)


def test_mkdir_directory_already_exists(temp_test_dir):
    """Tests behavior when the target directory already exists."""
    dir_name = "existing_dir"
    path = os.path.join(temp_test_dir, dir_name)

    # First successful creation
    mkdir(path)
    assert os.path.exists(path) is True

    # Second attempt (should raise FileExistsError in os.mkdir,
    # or the OS equivalent in os.makedirs depending on the flow)
    # Since the function uses os.mkdir when recursive=False, we expect FileExistsError.
    with pytest.raises(FileExistsError):
        mkdir(path, recursive=False)
