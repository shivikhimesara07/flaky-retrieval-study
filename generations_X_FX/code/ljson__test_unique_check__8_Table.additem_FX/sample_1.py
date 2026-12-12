import ljson.base.mem
import ljson.base.generic
import copy
import pytest

# --- Setup Data Structures ---
# Simple descriptor for testing
header_descriptor_ = {
    "id": {"type": "int", "modifiers": []},
    "name": {"type": "str", "modifiers": []},
    "unique_key": {"type": "int", "modifiers": ["unique"]},
    "other": {"type": "str", "modifiers": []}
}

# Initial data list (will be copied for each test)
initial_data = []


def setup_table(header_descriptor, data_list):
    """Helper function to set up a Table instance."""
    header_descriptor_copy = copy.copy(header_descriptor)
    header = ljson.base.generic.Header(header_descriptor_copy)
    table = ljson.base.mem.Table(header, data_list)
    return table


def test_additem_success_no_constraints():
    """Test adding a row when no uniqueness constraints are applied."""
    table = setup_table(header_descriptor_, initial_data)
    new_row = {"id": 1, "name": "Alice", "unique_key": 100, "other": "data"}

    table.additem(new_row)

    assert len(table.rows) == 1
    assert table.rows[0] == new_row


def test_additem_success_unique_value_ok():
    """Test adding a row where the unique key is new."""
    # Pre-populate data with one unique item
    initial_data.append({"id": 1, "name": "Alice", "unique_key": 10, "other": "a"})
    table = setup_table(header_descriptor_, initial_data)

    # Add a new row with a unique key that hasn't been used (20)
    new_row = {"id": 2, "name": "Bob", "unique_key": 20, "other": "b"}

    table.additem(new_row)

    assert len(table.rows) == 2
    assert table.rows[1] == new_row


def test_additem_failure_unique_violation():
    """Test that ValueError is raised when adding a row with a duplicate unique key."""
    # Pre-populate data with one unique item (key 10)
    initial_data.append({"id": 1, "name": "Alice", "unique_key": 10, "other": "a"})
    table = setup_table(header_descriptor_, initial_data)

    # Try to add a new row using the existing unique key (10)
    duplicate_row = {"id": 2, "name": "Charlie", "unique_key": 10, "other": "c"}

    with pytest.raises(ValueError) as e:
        table.additem(duplicate_row)

    # Assert the error message contains the expected key and value
    assert "Value 10 is not unique: 10" in str(e.value)
    # Ensure the row was not added
    assert len(table.rows) == 1


def test_additem_edge_case_empty_table():
    """Test adding the very first row (should always succeed)."""
    table = setup_table(header_descriptor_, initial_data)
    first_row = {"id": 1, "name": "First", "unique_key": 50, "other": "start"}

    table.additem(first_row)

    assert len(table.rows) == 1
    assert table.rows[0] == first_row


def test_additem_edge_case_empty_row():
    """Test adding an empty row (should succeed and append the empty dictionary)."""
    table = setup_table(header_descriptor_, initial_data)
    empty_row = {}

    table.additem(empty_row)

    assert len(table.rows) == 1
    assert table.rows[0] == empty_row
