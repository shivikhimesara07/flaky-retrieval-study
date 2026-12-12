import os
import os.path
import time
import pytest
from fs.fs import touch
from .setup import * # Assumes TEST_DIR and helper functions are defined here

def test_touch_on_new_file():
    """Tests that touch successfully creates a new file."""
    
    new_file = os.path.join(TEST_DIR, "new_file_create.txt")

    # Pre-check: Ensure the file does not exist
    if os.path.exists(new_file):
        os.remove(new_file)

    # Action
    touch(new_file)

    # Assertion
    assert os.path.exists(new_file) is True

    # Teardown
    os.remove(new_file)


def test_touch_on_existing_file():
    """Tests that touch updates the timestamp of an existing file."""
    
    existing_file = os.path.join(TEST_DIR, "existing_file_update.txt")
    
    # Pre-condition: Create the file manually
    with open(existing_file, 'w') as f:
        f.write("initial content")
        
    # Wait a moment to ensure a discernible timestamp difference
    time.sleep(0.01) 
    
    # Get initial modification time
    initial_mtime = os.path.getmtime(existing_file)

    # Action
    touch(existing_file)

    # Get new modification time
    new_mtime = os.path.getmtime(existing_file)

    # Assertion: The modification time should be newer than the initial time
    assert new_mtime > initial_mtime
    
    # Teardown
    os.remove(existing_file)


def test_touch_idempotent_on_existing_file():
    """Tests that calling touch multiple times on an existing file doesn't fail."""
    
    idempotent_file = os.path.join(TEST_DIR, "idempotent_file.txt")
    
    # Pre-condition: Create the file
    with open(idempotent_file, 'w') as f:
        f.write("data")
        
    # Action 1
    touch(idempotent_file)
    
    # Action 2 (Test idempotence)
    touch(idempotent_file)

    # Assertion: File still exists and no exceptions were raised
    assert os.path.exists(idempotent_file) is True

    # Teardown
    os.remove(idempotent_file)
