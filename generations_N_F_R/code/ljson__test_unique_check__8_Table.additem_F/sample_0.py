import pytest
import copy
from ljson.base.mem import Table
from ljson.base.generic import Header
from ljson.base.data import header_descriptor # Assuming this structure is available
# We need a placeholder for existing data structure, as the original test used 'data'
# We will use a simple dictionary list for existing rows
from typing import List, Dict

# --- Fixtures and Setup ---

def setup_table(header_descriptor: dict, initial_rows: List[Dict]) -> Table:
    """Helper to set up a Table instance."""
    header = Header(header_descriptor)
    # Note: Since Table.__init__ expects 'rows', we pass the initial list
    return Table(header, initial_rows)

# --- Test Cases ---

def test_additem_success_no_constraints():
    """Test adding a row when no unique constraints are defined."""
    # Setup: No constraints defined
    header_descriptor = copy.copy(header_descriptor)
    # Ensure no modifiers are set
    for k in header_descriptor:
        if 'modifiers' not in header_descriptor[k]:
            header_descriptor[k] = []

    table = setup_table(header_descriptor, [])
    new_row = {"id": 1, "name": "Alice"}

    # Action
    result = table.additem(new_row)

    # Assert
    assert len(table.rows) == 1
    assert table.rows[0] == new_row

def test_additem_success_unique_constraint_met():
    """Test adding a row where the unique constraint is satisfied."""
    # Setup: Define 'name' as unique
    header_descriptor = copy.copy(header_descriptor)
    header_descriptor["name"]["modifiers"] = ["unique"]

    # Initial data: one existing row
    initial_rows = [{"id": 1, "name": "Bob"}]
    table = setup_table(header_descriptor, initial_rows)

    # New data: a row with a different name
    new_row = {"id": 2, "name": "Charlie"}

    # Action
    result = table.additem(new_row)

    # Assert
    assert len(table.rows) == 2
    assert table.rows[1] == new_row

def test_additem_failure_unique_constraint_violation():
    """Test that ValueError is raised when adding a row that violates the unique constraint."""
    # Setup: Define 'name' as unique
    header_descriptor = copy.copy(header_descriptor)
    header_descriptor["name"]["modifiers"] = ["unique"]

    # Initial data: one existing row
    existing_name = "Bob"
    initial_rows = [{"id": 1, "name": existing_name}]
    table = setup_table(header_descriptor, initial_rows)

    # New data: attempts to use the existing name
    duplicate_row = {"id": 3, "name": existing_name}

    # Action and Assert
    with pytest.raises(ValueError) as excinfo:
        table.additem(duplicate_row)

    # Check the error message content
    assert f"Value name is not unique: {existing_name}" in str(excinfo.value)
    # Ensure the table state remains unchanged
    assert len(table.rows) == 1

def test_additem_handles_multiple_unique_constraints():
    """Test that a row is rejected if any defined unique constraint is violated."""
    # Setup: Define 'name' and 'id' as unique
    header_descriptor = copy.copy(header_descriptor)
    header_descriptor["name"]["modifiers"] = ["unique"]
    header_descriptor["id"]["modifiers"] = ["unique"]

    # Initial data: one existing row
    existing_row = {"id": 1, "name": "Alice"}
    initial_rows = [existing_row]
    table = setup_table(header_descriptor, initial_rows)

    # Attempt to add a row that violates the 'id' constraint
    violating_row = {"id": 1, "name": "Bob"}

    # Action and Assert
    with pytest.raises(ValueError):
        table.additem(violating_row)

    # Ensure the table state remains unchanged
    assert len(table.rows) == 1
