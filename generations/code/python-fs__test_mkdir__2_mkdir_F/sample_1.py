import pytest
import os
from fs.fs import mkdir
import tempfile

@pytest.mark.parametrize("path_structure, expected_recursive", [
    (["a", "b"], True),  # Standard recursive case
    (["c"], False),      # Standard non-recursive case
    (["d", "e", "f"], True), # Deep recursive case
])
def test_mkdir_success(path_structure, expected_recursive, tmp_path):
    """
    Tests successful creation of a directory structure.
    """
    # 1. Construct the target path
    target_dir = tmp_path / path_structure[-1]
    
    # 2. Check if the call parameters match the expected recursion level
    if not expected_recursive:
        # For non-recursive test, we must ensure the parent exists if we were
        # testing real file system behavior, but since we are testing mkdir 
        # which is designed to create the target, we rely on the implementation.
        pass

    # 3. Execute the function
    mkdir(str(target_dir), recursive=expected_recursive)

    # 4. Assertions
    assert os.path.isdir(target_dir)
    
    # Check that the intermediate paths are created if recursive
    if expected_recursive:
        for i in range(len(path_structure) - 1):
            intermediate_path = tmp_path / "/".join(path_structure[:i+1])
            assert os.path.isdir(intermediate_path)


def test_mkdir_non_recursive_fails_if_parent_missing(tmp_path):
    """
    Tests that mkdir fails if non-recursive and the parent path does not exist.
    (os.mkdir raises FileExistsError if parent doesn't exist, but we test the failure mode).
    """
    # Create a temporary directory where the parent is NOT created
    non_existent_parent = tmp_path / "nonexistent_parent"
    target_dir = tmp_path / "target"

    # Ensure the parent directory does not exist
    if os.path.exists(non_existent_parent):
        os.rmdir(non_existent_parent)

    # Use assertRaises to catch the expected OSError (or FileNotFoundError/OSError depending on OS)
    with pytest.raises(OSError):
        # The underlying os.mkdir is expected to fail if the parent path is missing
        mkdir(str(target_dir), recursive=False)


def test_mkdir_handles_existing_directory(tmp_path):
    """
    Tests that calling mkdir on an existing directory raises an error.
    """
    existing_dir = tmp_path / "existing_dir"
    os.makedirs(existing_dir)

    # Check both recursive and non-recursive calls
    with pytest.raises(FileExistsError):
        mkdir(str(existing_dir), recursive=True)

    with pytest.raises(FileExistsError):
        mkdir(str(existing_dir), recursive=False)
