import os
import pytest
import fs.fs

# Alias the function for cleaner test code
mkdir = fs.fs.mkdir

def test_mkdir_non_recursive_success(tmp_path):
    """Test successful creation of a single directory (non-recursive)."""
    # tmp_path provides a unique temporary directory object
    target_dir = tmp_path / "single_dir"

    # Act
    mkdir(str(target_dir), recursive=False)

    # Assert
    assert os.path.exists(target_dir)
    assert os.path.isdir(target_dir)

def test_mkdir_recursive_success(tmp_path):
    """Test successful creation of a nested directory structure (recursive)."""
    # Define a deep path
    nested_dir = tmp_path / "a" / "b" / "c"

    # Act
    mkdir(str(nested_dir), recursive=True)

    # Assert
    assert os.path.exists(nested_dir)
    assert os.path.isdir(nested_dir)

def test_mkdir_non_recursive_failure_target_exists(tmp_path):
    """Test failure when trying to create a directory that already exists (non-recursive)."""
    # Setup: create the directory first
    existing_dir = tmp_path / "existing_dir"
    os.makedirs(str(existing_dir))

    # Act & Assert
    with pytest.raises(FileExistsError):
        # Try to create it again, explicitly non-recursively
        mkdir(str(existing_dir), recursive=False)

def test_mkdir_recursive_failure_target_exists(tmp_path):
    """Test failure when trying to create a directory that already exists (recursive)."""
    # Setup: create the directory first
    existing_dir = tmp_path / "existing_dir"
    os.makedirs(str(existing_dir))

    # Act & Assert
    # os.makedirs handles existence gracefully by design, but if we were testing a system
    # call that strictly requires non-existence, it would fail. Since this wraps
    # os.makedirs, it should technically succeed unless intermediate steps fail.
    # However, for robustness, we assert it completes without error.
    try:
        mkdir(str(existing_dir), recursive=True)
    except Exception as e:
        pytest.fail(f"mkdir should not raise an exception if the directory already exists, but raised: {e}")


def test_mkdir_failure_parent_is_a_file(tmp_path):
    """Test failure when the intermediate path segment is a file, not a directory."""
    # Setup: create a file named 'parent_file'
    parent_file = tmp_path / "parent_file"
    parent_file.write_text("This is a file.")

    # Target path: parent_file/child_dir
    target_path = str(parent_file / "child_dir")

    # Act & Assert (Non-recursive attempt)
    # os.mkdir will fail if the parent path is a file
    with pytest.raises((NotADirectoryError, OSError)):
        mkdir(target_path, recursive=False)

    # Act & Assert (Recursive attempt)
    # os.makedirs will also fail if an intermediate segment is a file
    with pytest.raises((NotADirectoryError, OSError)):
        mkdir(target_path, recursive=True)


def test_mkdir_failure_permission_denied(tmp_path, monkeypatch):
    """Test failure when the process lacks permissions to create the directory."""
    # We need to simulate a scenario where the OS prevents creation.
    # This is complex to achieve reliably across systems, so we mock os.mkdir/os.makedirs.

    def mock_os_mkdir(path, **kwargs):
        raise PermissionError("Permission denied")

    def mock_os_makedirs(path, **kwargs):
        raise PermissionError("Permission denied")

    # Patch the underlying os calls used by mkdir
    with monkeypatch.context() as m:
        # We need to patch os.mkdir and os.makedirs if we want to test the wrapper behavior
        import fs.fs
        
        # Temporarily replace the internal functions (this is aggressive, but necessary for perfect isolation)
        fs.fs.os.mkdir = mock_os_mkdir
        fs.fs.os.makedirs = mock_os_makedirs

        target_dir = tmp_path / "protected_dir"
        
        # Test non-recursive failure
        with pytest.raises(PermissionError):
            mkdir(str(target_dir), recursive=False)

        # Test recursive failure
        with pytest.raises(PermissionError):
            mkdir(str(target_dir), recursive=True)
