import pytest
import copy
from ljson.base.mem import Table
from ljson.base.generic import Header

# Mock structures needed to run the tests without full dependency on the project's data module
# We will define minimal versions of data and descriptor based on the usage in the example
# and the structure required for Table initialization.

def mock_item(value):
    return {"name": value, "age": 10}

# --- Test Case 1: Successful addition (No uniqueness constraints) ---
def test_additem_success_no_constraints():
    # Setup a header with no unique modifiers
    header_descriptor = {"name": {"type": "string", "modifiers": []}}
    header = Header(header_descriptor)
    table = Table(header, [])

    # Add the first item
    table.additem(mock_item("alice"))
    assert len(table.rows) == 1
    assert table.rows[0] == mock_item("alice")

    # Add the second item
    table.additem(mock_item("bob"))
    assert len(table.rows) == 2
    assert table.rows[1] == mock_item("bob")

# --- Test Case 2: Uniqueness constraint violation ---
def test_additem_failure_unique_violation():
    # Setup a header where 'name' is unique
    header_descriptor = {"name": {"type": "string", "modifiers": ["unique"]}}
    header = Header(header_descriptor)
    table = Table(header, [])

    # Add the first item (setting the unique value)
    table.additem(mock_item("chris"))

    # Attempt to add an item with the same unique value
    with pytest.raises(ValueError) as excinfo:
        table.additem(mock_item("chris"))

    # Verify the error message structure
    assert "Value name is not unique: chris" in str(excinfo.value)

    # Ensure the table size hasn't increased
    assert len(table.rows) == 1

# --- Test Case 3: Mixed fields (Some unique, some not) ---
def test_additem_success_mixed_constraints():
    # Setup header: 'name' is unique, 'age' is not
    header_descriptor = {
        "name": {"type": "string", "modifiers": ["unique"]},
        "age": {"type": "integer", "modifiers": []}
    }
    header = Header(header_descriptor)
    table = Table(header, [])

    # 1. Add initial item
    table.additem({"name": "alice", "age": 20})
    assert len(table.rows) == 1

    # 2. Add second item (different name, same age) - should succeed
    table.additem({"name": "bob", "age": 20})
    assert len(table.rows) == 2

    # 3. Attempt to add item with duplicate name - should fail
    with pytest.raises(ValueError):
        table.additem({"name": "alice", "age": 30})

    # Ensure only 2 items were added
    assert len(table.rows) == 2

# --- Test Case 4: Handling empty rows (Should pass silently) ---
def test_additem_success_empty_row():
    header_descriptor = {"name": {"type": "string", "modifiers": []}}
    header = Header(header_descriptor)
    table = Table(header, [])

    # Add item with only one field
    table.additem({"name": "single"})
    assert len(table.rows) == 1

    # Add an empty row (This assumes the underlying list append handles it)
    table.additem({})
    assert len(table.rows) == 2
    assert table.rows[1] == {}
