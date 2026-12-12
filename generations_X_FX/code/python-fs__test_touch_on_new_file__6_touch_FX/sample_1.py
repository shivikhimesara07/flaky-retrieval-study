import os
import os.path
import time
import pytest
import fs
from fs.fs import touch
from .setup import *


def test_touch_on_new_file():
    """Tests that touch creates a file if it does not exist."""
    new_file = os.path.join(TEST_DIR, "test_touch_new.txt")

    # Setup: Ensure the file does not exist
    if os.path.exists(new_file):
        os.remove(new_file)

    # Action
    touch(new_file)

    # Assertions
    assert os.path.exists(new_file) is True

    # Teardown
    os.remove(new_file)


def test_touch_on_existing_file():
    """Tests that touch updates the modification time of an existing file."""
    existing_file = os.path.join(TEST_DIR, "test_touch_existing.txt")

    # Setup: Create the file and record initial time
    with open(existing_file, 'w') as f:
        f.write("Initial content")

    initial_mtime = os.path.getmtime(existing_file)

    # Wait briefly to ensure the next touch operation results in a distinct, later time
    time.sleep(0.05)

    # Action
    touch(existing_file)

    # Assertions
    new_mtime = os.path.getmtime(existing_file)
    # The new modification time must be greater than the initial modification time
    assert new_mtime > initial_mtime

    # Teardown
    os.remove(existing_file)
