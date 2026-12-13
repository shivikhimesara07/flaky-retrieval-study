import pytest
import copy
# Assuming the structure provided in the prompt means we can import these
from ljson.base.mem import Table
# We need mock structures for the test environment to run
# These structures mimic the imports used in the example test.
class MockHeader:
    def __init__(self, descriptor):
        self.descriptor = descriptor

    def check_data(self, k, v):
        # Minimal implementation for dependency satisfaction
        pass

# Mock Data/Descriptors
header_descriptor = {
    "name": {"modifiers": []},
    "age": {"modifiers": []},
}

def mock_item_meg():
    return {"name": "alice", "age": 30}

def setup_table(header_descriptor, initial_rows):
    """Helper function to create a configured Table object."""
    header = MockHeader(header_descriptor)
    table = Table(header, initial_rows)
    return table

def test_additem_success_no_constraints():
    """Tests that an item is successfully added when no uniqueness constraints are active."""
    # Setup: No unique modifiers
    header_descriptor_ = copy.copy(header_descriptor)
    table = setup_table(header_descriptor_, [])
    
    new_item = {"name": "bob", "age": 25}
    
    table.additem(new_item)
    
    assert new_item in table.rows
    assert len(table.rows) == 1

def test_additem_success_after_initial_load():
    """Tests that an item is successfully added when the table is not empty, provided constraints are met."""
    # Setup: No unique modifiers
    header_descriptor_ = copy.copy(header_descriptor)
    initial_rows = [{"name": "alice", "age": 30}]
    table = setup_table(header_descriptor_, initial_rows)
    
    new_item = {"name": "bob", "age": 25}
    
    table.additem(new_item)
    
    assert len(table.rows) == 2
    assert new_item in table.rows

def test_additem_failure_unique_violation():
    """Tests that ValueError is raised when adding an item that violates a unique constraint."""
    
    # Setup: Set the 'name' field to be unique
    header_descriptor_ = copy.copy(header_descriptor)
    header_descriptor_["name"]["modifiers"] = ["unique"]
    
    # Initial data setup (contains the unique name 'alice')
    initial_rows = [{"name": "alice", "age": 30}]
    table = setup_table(header_descriptor_, initial_rows)
    
    # Attempt to add a new row with the same unique name
    violating_item = {"name": "alice", "age": 40}

    with pytest.raises(ValueError) as excinfo:
        table.additem(violating_item)
    
    assert "Value name is not unique: alice" in str(excinfo.value)
    # Ensure the row was NOT added
    assert len(table.rows) == 1

def test_additem_unique_check_field_not_present_in_row():
    """
    Tests that if the unique field is missing from the row, the additem logic
    (which iterates through row.items()) will not trigger the unique check
    for that specific field, and the item will still be added.
    
    (Note: This test relies on the assumption that the header check_data 
    would normally fail if a required field was missing, but we focus only 
    on the uniqueness check logic here).
    """
    # Setup: 'name' is unique
    header_descriptor_ = copy.copy(header_descriptor)
    header_descriptor_["name"]["modifiers"] = ["unique"]
    
    # Initial data setup
    initial_rows = [{"name": "alice", "age": 30}]
    table = setup_table(header_descriptor_, initial_rows)

    # Item missing the unique key 'name'
    non_unique_item = {"age": 40}

    # The code iterates over row.items(), and since 'name' is missing,
    # the unique check for 'name' is never reached.
    table.additem(non_unique_item)

    assert len(table.rows) == 2
