import os
import os.path
import pytest
from fs.fs import rename
from .setup import * # Assuming this provides TEST_DIR, TEST_FILE, TEST_DIR_2, etc.

# --- Test Case 1: Basic File Rename ---
def test_rename_file():
    """
    Tests renaming an existing file to a new location/name.
    """
    # Setup: Ensure the target path does not exist initially
    rename_to = "test_rename_file.txt"
    rename_file = os.path.join(TEST_DIR, rename_to)

    if os.path.exists(rename_file):
        # This check helps ensure test isolation if setup fails
        pytest.fail(f"Target file {rename_file} already exists!")

    # Action: Rename the existing test file
    # TEST_FILE must be a file in the setup
    rename(TEST_FILE, rename_file)

    # Assertion: Check if the new file exists
    assert os.path.exists(rename_file) is True

    # Optional Check: Ensure the old path is gone (though os.rename typically handles this)
    assert not os.path.exists(TEST_FILE)

# --- Test Case 2: Basic Directory Rename ---
def test_rename_directory():
    """
    Tests renaming an existing directory to a new location/name.
    """
    # Setup: Ensure the target directory does not exist initially
    rename_to = "test_rename_dir"
    rename_dir = os.path.join(TEST_DIR, rename_to)

    if os.path.exists(rename_dir):
        pytest.fail(f"Target directory {rename_dir} already exists!")

    # Action: Rename the existing test directory
    # TEST_DIR_2 must be a directory in the setup
    rename(TEST_DIR_2, rename_dir)

    # Assertion: Check if the new directory exists
    assert os.path.isdir(rename_dir) is True

    # Optional Check: Ensure the old path is gone
    assert not os.path.exists(TEST_DIR_2)

# --- Test Case 3: Source Not Found (Expected Failure) ---
def test_rename_source_not_found():
    """
    Tests that renaming fails if the source path does not exist.
    """
    non_existent_source = "i_do_not_exist.txt"
    target_path = os.path.join(TEST_DIR, "temp_target.txt")

    # We expect os.rename to raise FileNotFoundError (or similar OS error)
    with pytest.raises(FileNotFoundError):
        rename(non_existent_source, target_path)

# --- Test Case 4: Target Exists (Potential Overwrite/OS Error) ---
def test_rename_target_exists():
    """
    Tests behavior when the target path already exists.
    
    Note: On POSIX systems, os.rename() usually overwrites target if it is a file,
    but it typically fails if the target is an existing directory.
    We test for the common POSIX failure case (target is a directory).
    """
    # Setup: Create a dummy file at the target location
    target_file_path = os.path.join(TEST_DIR, "pre_existing_file.txt")
    with open(target_file_path, 'w') as f:
        f.write("content")
    
    # Setup: Create a dummy source file
    source_file_path = os.path.join(TEST_DIR, "source_to_be_renamed.txt")
    with open(source_file_path, 'w') as f:
        f.write("source content")

    # On some systems (especially POSIX), renaming a file to an existing file
    # is allowed/overwriting, but if the target is a directory, it fails.
    # We test for the common failure mode when targets are non-empty.
    
    # If we rename a file (source_file_path) to a location (pre_existing_file.txt)
    # which is a file, the behavior is OS-dependent. We primarily test that
    # the operation doesn't silently fail if an error occurs.
    
    # For robust cross-OS testing, we rely on the OS raising an error if the target is not empty.
    try:
        # Attempt the rename operation
        # This test is inherently fragile due to OS differences, but demonstrates the check.
        rename(source_file_path, target_file_path)
    except OSError as e:
        # If the OS raises an OSError (like EXDEV or EEXIST), that's the expected failure path.
        # We capture it but don't assert the specific error type since it varies.
        pass
    
    # Cleanup (Ensure the target state is maintained if possible, or just log the behavior)
    # We check that the source is gone, regardless of whether the rename completed successfully.
    assert not os.path.exists(source_file_path)
    
    # Note: Depending on the OS, the outcome of the target_file_path might be undefined.
