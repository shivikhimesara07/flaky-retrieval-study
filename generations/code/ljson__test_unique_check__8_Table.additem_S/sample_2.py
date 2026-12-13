import ljson.slapdash.mem
import ljson.slapdash.generic
import copy
import pytest
from typing import List, Dict

# Helper function to create a basic Table instance
def setup_table(header_descriptor: Dict, initial_rows: List[Dict]) -> ljson.slapdash.mem.Table:
    header = ljson.slapdash.generic.SlapdashHeader(header_descriptor)
    table = ljson.slapdash.mem.Table(header, initial_rows)
    return table

def test_additem_success_empty_table():
    """Test adding the first item to an empty table."""
    header_descriptor = {"name": {"modifiers": []}}
    table = setup_table(header_descriptor, [])
    new_row = {"name": "Alice"}

    table.additem(new_row)

    assert list(table) == [new_row]
    assert len(table.rows) == 1

def test_additem_success_no_constraints():
    """Test adding an item when no unique constraints exist."""
    header_descriptor = {"name": {"modifiers": []}}
    initial_rows = [{"name": "Alice"}]
    table = setup_table(header_descriptor, initial_rows)
    new_row = {"name": "Bob"}

    table.additem(new_row)

    assert list(table) == [{"name": "Alice"}, {"name": "Bob"}]
    assert len(table.rows) == 2

def test_additem_success_unique_constraint_met():
    """Test adding an item where the unique constraint is satisfied."""
    # Setup: 'name' is unique, 'lname' is not.
    header_descriptor = {
        "name": {"modifiers": ["unique"]},
        "lname": {"modifiers": []}
    }
    # Initial data: Alice
    initial_rows = [{"name": "Alice", "lname": "Smith"}]
    table = setup_table(header_descriptor, initial_rows)

    # Add new data: Bob
    new_row = {"name": "Bob", "lname": "Jones"}
    
    # Should pass because 'Bob' is not 'Alice'
    table.additem(new_row)

    expected_rows = [{"name": "Alice", "lname": "Smith"}, {"name": "Bob", "lname": "Jones"}]
    assert list(table) == expected_rows
    assert len(table.rows) == 2


def test_additem_failure_unique_constraint_violation():
    """Test that adding a row with a duplicate unique value raises ValueError."""
    # Setup: 'name' is unique
    header_descriptor = {
        "name": {"modifiers": ["unique"]},
        "age": {"modifiers": []}
    }
    # Initial data: Alice
    initial_rows = [{"name": "Alice", "age": 30}]
    table = setup_table(header_descriptor, initial_rows)

    # Attempt to add data: Another Alice
    duplicate_row = {"name": "Alice", "age": 31}

    with pytest.raises(ValueError) as excinfo:
        table.additem(duplicate_row)

    # Check the error message content
    assert "is not unique" in str(excinfo.value)
    assert "name" in str(excinfo.value)
    assert "Alice" in str(excinfo.value)

def test_additem_failure_unique_constraint_violation_at_start():
    """Test uniqueness check when the table is empty, but the item itself violates a rule (though this test focuses on the check mechanism, not the header check)."""
    # This is a sanity check to ensure the logic doesn't crash if it thinks there are existing values when there aren't.
    
    # Setup: 'name' is unique
    header_descriptor = {
        "name": {"modifiers": ["unique"]},
        "age": {"modifiers": []}
    }
    # Initial data: []
    table = setup_table(header_descriptor, [])

    # Attempt to add data: Alice (This should succeed, as there are no existing values)
    new_row = {"name": "Alice", "age": 30}
    
    table.additem(new_row)
    
    assert len(table.rows) == 1
    
    # If we tried to make the initial data match the new data, the test above would cover it.
    # This test confirms that the logic for `values = [r[k] for r in self.rows]` handles an empty self.rows gracefully.

def test_additem_partial_row_behavior():
    """
    Test behavior when a row is missing some fields. 
    
    NOTE: The implementation only checks for uniqueness of existing fields in the row. 
    It does not validate that all fields are present. We test that existing fields are checked.
    """
    # Setup: 'name' is unique
    header_descriptor = {
        "name": {"modifiers": ["unique"]},
        "lname": {"modifiers": []}
    }
    # Initial data: Alice
    initial_rows = [{"name": "Alice", "lname": "Smith"}]
    table = setup_table(header_descriptor, initial_rows)

    # New row is missing 'lname'
    new_row = {"name": "Bob"}
    
    # Should succeed as 'name' ("Bob") is unique
    table.additem(new_row)
    
    # The row is appended as-is, even if incomplete
    assert list(table) == [{"name": "Alice", "lname": "Smith"}, {"name": "Bob"}]
    assert len(table.rows) == 2
