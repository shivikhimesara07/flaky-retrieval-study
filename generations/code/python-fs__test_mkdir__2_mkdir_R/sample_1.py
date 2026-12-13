import os.path
import fs
import pytest
# Assuming .setup provides TEST_DIR and necessary configurations
from .setup import * 
import errno

def test_mkdir_success_basic():
    """Test successful creation of a single-level directory."""
    dir_name = "test_mkdir_basic"
    path = os.path.join(TEST_DIR, dir_name)

    if os.path.exists(path):
        # Clean up if previous run left it behind
        os.rmdir(path)

    # Use default (recursive=True)
    fs.mkdir(path) 

    assert os.path.exists(path) is True
    assert os.path.isdir(path) is True

def test_mkdir_success_recursive():
    """Test successful creation of a deep directory structure."""
    dir_name = "test_mkdir_recursive/subdir/deep"
    path = os.path.join(TEST_DIR, dir_name)

    if os.path.exists(path):
        # Clean up if previous run left it behind
        import shutil
        shutil.rmtree(path)

    # Explicitly setting recursive=True
    fs.mkdir(path, recursive=True)

    assert os.path.exists(path) is True
    assert os.path.isdir(path) is True

def test_mkdir_failure_non_recursive_parent_missing():
    """
    Test that mkdir fails if the parent directory does not exist 
    when recursive=False.
    """
    # We define a path where the parent 'missing_parent' does not exist
    dir_name = "missing_parent/target"
    path = os.path.join(TEST_DIR, dir_name)

    # Ensure the parent is definitely missing
    missing_parent_path = os.path.join(TEST_DIR, "missing_parent")
    if os.path.exists(missing_parent_path):
        os.rmdir(missing_parent_path)

    try:
        # This should fail because os.mkdir requires the parent to exist
        fs.mkdir(path, recursive=False)
        # If it reaches here, the test failed
        assert False, "mkdir should have raised an exception because parent was missing."
    except FileNotFoundError:
        # FileNotFoundError is the expected behavior when os.mkdir fails
        pass
    except OSError as e:
        # On some systems, this might manifest as a generic OSError
        if e.errno == errno.ENOENT:
            pass
        else:
            raise

def test_mkdir_failure_already_exists():
    """Test that mkdir fails if the target directory already exists."""
    dir_name = "test_mkdir_exists"
    path = os.path.join(TEST_DIR, dir_name)

    # 1. Ensure it exists initially
    os.mkdir(path)

    try:
        # 2. Attempt to create it again
        fs.mkdir(path)
        # If it reaches here, the test failed
        assert False, "mkdir should have raised an exception because the directory already exists."
    except FileExistsError:
        # Expected behavior for os.mkdir when the target already exists
        pass
    except OSError as e:
        # Catching potential OS-specific errors
        if e.errno == errno.EEXIST:
            pass
        else:
            raise
    finally:
        # Cleanup
        os.rmdir(path)
