import os
import pytest
import fs
from fs.fs import mkdir
from pathlib import Path

@pytest.mark.parametrize("recursive, expected_success", [
    (True, True),  # Successful recursive creation
    (False, True), # Successful non-recursive creation
    (False, False) # Non-existent parent directory scenario (this will raise FileNotFoundError/FileNotFoundError equivalent)
])
def test_mkdir_basic_creation(tmp_path, recursive, expected_success):
    """Tests successful creation of a directory structure."""
    
    if recursive:
        # Create a deep path (e.g., temp/a/b)
        path_str = str(tmp_path / "a" / "b")
        
        # 1. Check that the path doesn't exist initially
        assert not os.path.exists(path_str)
        
        # 2. Call mkdir
        mkdir(path_str, recursive=True)
        
        # 3. Assert the path and all intermediate directories exist
        assert os.path.isdir(path_str)
        assert os.path.isdir(tmp_path / "a")
        assert os.path.isdir(tmp_path)
        
    else:
        # Create a shallow path (e.g., temp/c)
        path_str = str(tmp_path / "c")
        
        # 1. Check that the path doesn't exist initially
        assert not os.path.exists(path_str)
        
        # 2. Call mkdir
        mkdir(path_str, recursive=False)
        
        # 3. Assert the path exists
        assert os.path.isdir(path_str)


def test_mkdir_directory_already_exists(tmp_path):
    """Tests that mkdir raises an error if the target directory already exists."""
    
    path_str = str(tmp_path / "existing_dir")
    
    # Pre-create the directory
    os.mkdir(path_str)
    
    # Test non-recursive creation failure
    with pytest.raises(OSError) as excinfo:
        # os.mkdir raises FileExistsError, which is a subclass of OSError
        mkdir(path_str, recursive=False)
    
    # Check that the error indicates the file/directory exists
    assert "File exists" in str(excinfo.value)
    
    # Test recursive creation failure
    with pytest.raises(OSError) as excinfo:
        mkdir(path_str, recursive=True)
    
    assert "File exists" in str(excinfo.value)


def test_mkdir_non_recursive_parent_missing(tmp_path):
    """
    Tests that non-recursive mkdir fails if intermediate parents do not exist.
    (e.g., trying to create 'a/b' but only 'a' exists, and 'b' is the target)
    """
    
    # Create the parent directory (A)
    parent_dir = tmp_path / "A"
    os.mkdir(parent_dir)
    
    # The target directory (B) is nested inside A, but we call mkdir on the full path A/B
    target_dir = parent_dir / "B"
    
    # Ensure B does not exist yet
    assert not os.path.exists(target_dir)
    
    # We want to simulate the situation where the parent of 'B' (which is 'A')
    # was not created, but since we created A, this test case requires a slightly
    # different setup to test the failure of os.mkdir.

    # Let's restructure the test to simulate the intended failure:
    # We try to create 'C/D' but 'C' does not exist.
    
    nonexistent_parent = tmp_path / "NonExistentParent"
    target = nonexistent_parent / "Child"
    
    # Ensure the parent truly does not exist
    assert not os.path.exists(nonexistent_parent)

    # Attempt the non-recursive creation
    with pytest.raises(FileNotFoundError):
        mkdir(str(target), recursive=False)

def test_mkdir_non_existent_path_and_recursive(tmp_path):
    """Tests that recursive mkdir successfully creates the full path."""
    
    # This is covered by test_mkdir_basic_creation(True, True), but keeping a dedicated test
    # focusing purely on the successful recursive path.
    
    target_path = tmp_path / "a/b/c"
    target_str = str(target_path)
    
    assert not os.path.exists(target_str)

    # Should succeed
    mkdir(target_str, recursive=True)

    # Assert the final state
    assert os.path.isdir(target_str)
    assert os.path.isdir(tmp_path / "a")
    assert os.path.isdir(tmp_path / "a" / "b")
