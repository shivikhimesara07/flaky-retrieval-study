import os
import pytest
from fs.fs import rename

@pytest.fixture
def setup_file(tmp_path):
    """Fixture to create a temporary file."""
    file_path = tmp_path / "test_file.txt"
    file_path.write_text("content")
    return str(file_path), str(tmp_path)

@pytest.fixture
def setup_directory(tmp_path):
    """Fixture to create a temporary directory."""
    dir_path = tmp_path / "test_dir"
    dir_path.mkdir()
    return str(dir_path), str(tmp_path)

def test_rename_file_success(setup_file):
    """Tests successful renaming of a file."""
    old_path, tmp_dir = setup_file
    new_path = os.path.join(tmp_dir, "renamed_file.txt")

    # Ensure old file exists
    assert os.path.exists(old_path) is True

    rename(old_path, new_path)

    # Assert old file is gone and new file exists
    assert os.path.exists(old_path) is False
    assert os.path.exists(new_path) is True

def test_rename_directory_success(setup_directory):
    """Tests successful renaming of a directory."""
    old_path, tmp_dir = setup_directory
    new_path = os.path.join(tmp_dir, "renamed_dir")

    # Ensure old directory exists
    assert os.path.isdir(old_path) is True

    rename(old_path, new_path)

    # Assert old directory is gone and new directory exists
    assert os.path.isdir(old_path) is False
    assert os.path.isdir(new_path) is True

def test_rename_source_not_found():
    """Tests failure when the source path does not exist."""
    old_path = "/non/existent/path"
    new_path = "/some/new/path"

    # os.rename typically raises FileNotFoundError or OSError
    with pytest.raises((FileNotFoundError, OSError)):
        rename(old_path, new_path)

def test_rename_destination_exists_file_overwrite(tmp_path):
    """Tests failure when destination exists and is a file."""
    old_path = os.path.join(tmp_path, "source.txt")
    new_path = os.path.join(tmp_path, "destination.txt")

    # Create source file
    with open(old_path, "w") as f:
        f.write("data")

    # Create destination file
    with open(new_path, "w") as f:
        f.write("existing data")

    # os.rename behavior on overwrite depends on OS.
    # On Unix, rename generally overwrites unless restricted.
    # If we assume standard POSIX behavior where overwrite is allowed,
    # we test success. If we assume Python's default behavior for FS abstraction
    # often requires explicit handling or fails on collision, we test failure.
    # Since the underlying function is os.rename, we test the typical failure mode (FileExistsError)
    # if the environment/OS prevents overwriting, or test success if it allows it.
    # Given the project context, we assume the standard library behavior (overwrite is fine).
    
    # Test successful overwrite (standard os.rename behavior)
    rename(old_path, new_path)
    assert os.path.exists(new_path) is True
    
    # Verify content was replaced
    with open(new_path, "r") as f:
        content = f.read()
        assert content == "data"

def test_rename_destination_exists_directory(tmp_path, setup_file):
    """Tests failure when destination exists and is a directory."""
    old_path, _ = setup_file
    new_path = os.path.join(tmp_path, "existing_dir")
    
    # Create destination directory
    os.makedirs(new_path)

    # os.rename behavior: renaming a file onto an existing directory usually fails.
    with pytest.raises((OSError, FileExistsError)):
        rename(old_path, new_path)

def test_rename_idempotency(setup_file):
    """Tests renaming a file to itself."""
    old_path, tmp_dir = setup_file
    
    # Test rename(old_path, old_path)
    # This should be safe and succeed (or raise no error)
    try:
        rename(old_path, old_path)
    except Exception as e:
        pytest.fail(f"Renaming file to itself failed: {e}")

    # Assert file still exists
    assert os.path.exists(old_path) is True
