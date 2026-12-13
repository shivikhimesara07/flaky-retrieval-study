import ljson.base.mem
import ljson.base.generic
import copy
import pytest
from .data import data, header_descriptor, item_meg

def setup_table(header_descriptor, initial_rows):
    """Helper function to set up a Table instance."""
    header = ljson.base.generic.Header(header_descriptor)
    table = ljson.base.mem.Table(header, initial_rows)
    return table

def test_additem_success_no_constraints():
    """Test that a row is successfully added when no constraints are violated."""
    # Setup: No unique constraints
    header_descriptor_ = copy.copy(header_descriptor)
    # Ensure no 'unique' modifiers are set for any column
    for k in header_descriptor_['name']:
        if 'modifiers' not in header_descriptor_[k]:
            header_descriptor_[k]['modifiers'] = []
        if 'unique' in header_descriptor_[k]['modifiers']:
            header_descriptor_[k]['modifiers'].remove('unique')

    table = setup_table(header_descriptor_, [])
    new_row = {"age": 30, "name": "alice", "lname": "smith"}

    # Action
    table.additem(new_row)

    # Assertion
    assert len(table.rows) == 1
    assert table.rows[0] == new_row

def test_additem_success_after_existing_rows():
    """Test that a row is successfully added if it does not violate constraints."""
    # Setup: No unique constraints
    header_descriptor_ = copy.copy(header_descriptor)
    for k in header_descriptor_['name']:
        if 'modifiers' not in header_descriptor_[k]:
            header_descriptor_[k]['modifiers'] = []
        if 'unique' in header_descriptor_[k]['modifiers']:
            header_descriptor_[k]['modifiers'].remove('unique')

    # Initial data setup
    initial_rows = [
        {"age": 25, "name": "bob", "lname": "jones"},
        {"age": 40, "name": "eve", "lname": "parker"},
    ]
    table = setup_table(header_descriptor_, initial_rows)

    # Action
    new_row = {"age": 30, "name": "charlie", "lname": "brown"}
    table.additem(new_row)

    # Assertion
    assert len(table.rows) == 3
    assert table.rows[-1] == new_row

def test_additem_success_when_table_is_empty():
    """Test that the first item is added successfully even if unique constraints exist."""
    # Setup: Unique constraint on 'name'
    header_descriptor_ = copy.copy(header_descriptor)
    # Assuming 'name' is a key in the descriptor
    if 'name' in header_descriptor_:
        header_descriptor_['name']['modifiers'] = ["unique"]

    # Empty table
    table = setup_table(header_descriptor_, [])
    
    # Action
    new_row = {"age": 10, "name": "first", "lname": "test"}
    table.additem(new_row)

    # Assertion
    assert len(table.rows) == 1
    assert table.rows[0] == new_row

def test_additem_raises_valueerror_on_duplicate_unique_value():
    """Test that a ValueError is raised if the added item violates a unique constraint."""
    
    # Setup: Unique constraint on 'name'
    header_descriptor_ = copy.copy(header_descriptor)
    if 'name' in header_descriptor_:
        header_descriptor_['name']['modifiers'] = ["unique"]

    # Initial data setup containing a unique value (e.g., "chris")
    initial_rows = [
        {"age": 20, "name": "chris", "lname": "sample"},
        {"age": 30, "name": "dana", "lname": "sample2"},
    ]
    table = setup_table(header_descriptor_, initial_rows)

    # Attempt to add a row with a duplicate 'name' ("chris")
    duplicate_row = {"age": 40, "name": "chris", "lname": "griffin"}

    # Action and Assertion
    with pytest.raises(ValueError) as excinfo:
        table.additem(duplicate_row)

    # Optional: Check the error message format (matches existing tests)
    assert "Value name is not unique: chris" in str(excinfo.value)
    
    # Ensure the row was NOT added
    assert len(table.rows) == 2
