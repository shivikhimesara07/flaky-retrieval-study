import os
import os.path
import pytest
import fs.fs
from fs.fs import mkdir
from .setup import *

# --- Helper functions for setup/teardown ---

def setup_test_dir(path):
    """Ensures the path is clean and ready for testing."""
    if os.path.exists(path):
        # This is a simplified cleanup, os.removedirs is safer for nested dirs
        # but we assume the test runner manages the overall TEST_DIR cleanup.
        try:
            os.removedirs(path)
        except OSError:
            # If removedirs fails (e.g., path wasn't fully nested), just remove the file/dir
            if os.path.exists(path):
                os.rmdir(path)
    os.makedirs(path, exist_ok=True)

# --- Test Cases ---

def test_mkdir_recursive_default():
    """Tests successful creation of nested directories using default recursive=True."""
    dir_name = "foo/bar/baz"
    path = os.path.join(TEST_DIR, dir_name)

    setup_test_dir(path)

    try:
        mkdir(path)
        assert os.path.exists(path) is True
    finally:
        # Clean up the created structure
        os.removedirs(path)

def test_mkdir_recursive_already_exists():
    """Tests that mkdir succeeds if the directory already exists (default behavior of os.makedirs)."""
    dir_name = "foo/bar/baz"
    path = os.path.join(TEST_DIR, dir_name)

    setup_test_dir(path)

    try:
        # First run creates it
        mkdir(path)
        assert os.path.exists(path) is True

        # Second run should not raise an error
        mkdir(path)
        assert os.path.exists(path) is True
    finally:
        os.removedirs(path)

def test_mkdir_non_recursive_simple():
    """Tests successful creation of a single level directory (recursive=False)."""
    dir_name = "simple_dir"
    path = os.path.join(TEST_DIR, dir_name)

    setup_test_dir(path)

    try:
        mkdir(path, recursive=False)
        assert os.path.isdir(path) is True
    finally:
        os.rmdir(path)

def test_mkdir_non_recursive_failure_parent_missing():
    """Tests failure when trying to create a non-recursive directory whose parent does not exist."""
    dir_name = "non_existent/subdir"
    path = os.path.join(TEST_DIR, dir_name)

    # Ensure the parent directory is NOT created
    if os.path.exists(os.path.dirname(path)):
        os.rmdir(os.path.dirname(path))

    try:
        # Expecting an OSError because os.mkdir requires the parent to exist
        with pytest.raises(OSError):
            mkdir(path, recursive=False)
    finally:
        # Clean up if the directory somehow got created
        if os.path.exists(path):
            os.rmdir(path)

def test_mkdir_non_recursive_failure_already_exists():
    """Tests failure when trying to create a non-recursive directory that already exists."""
    dir_name = "existing_dir"
    path = os.path.join(TEST_DIR, dir_name)

    # Setup existing directory
    setup_test_dir(path)

    try:
        # Expecting an OSError because os.mkdir fails if the directory exists
        with pytest.raises(OSError):
            mkdir(path, recursive=False)
    finally:
        # Clean up
        os.rmdir(path)

def test_mkdir_with_kwargs():
    """Tests that keyword arguments (like mode/permissions) are passed through."""
    dir_name = "perm_test"
    path = os.path.join(TEST_DIR, dir_name)
    mode = 0o777

    setup_test_dir(path)

    try:
        # Note: Permission testing is highly dependent on the OS and user privileges.
        # We primarily verify that the argument is passed and the directory is created.
        mkdir(path, recursive=True, mode=mode)
        assert os.path.isdir(path) is True
    finally:
        os.removedirs(path)
