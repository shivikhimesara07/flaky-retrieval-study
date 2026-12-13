import copy
import pytest
from ljson.base.mem import Table
from ljson.base.generic import Header
# Assuming we need a standard descriptor structure for testing
# We will mock the descriptors if the real ones aren't available,
# but we will mimic the structure required by the class definition.

# --- Helper setup functions ---

def create_mock_header(descriptors, has_unique_constraint=False):
    """Creates a Header object based on provided descriptors."""
    return Header(descriptors)

def create_table(header, initial_rows=None):
    """Creates a Table object."""
    # We must ensure the initial_rows is a list of dictionaries
    return Table(header, initial_rows or [])

# --- Test Cases ---

def test_additem_success_non_unique_columns():
    """Test that a row is successfully added when there are no unique constraints."""
    # Setup: No unique constraints defined
    header_descriptor = {
        "id": {"modifiers": []},
        "name": {"modifiers": []}
    }
    header = create_mock_header(header_descriptor)
    table = create_table(header)

    # Action
    new_row = {"id": 3, "name": "Charlie"}
    table.additem(new_row)

    # Assertion
    assert new_row in table.rows
    assert len(table.rows) == 1

def test_additem_success_first_item():
    """Test that the first item is added successfully even if constraints exist."""
    # Setup: Unique constraint exists on 'name'
    header_descriptor = {
        "id": {"modifiers": []},
        "name": {"modifiers": ["unique"]}
    }
    header = create_mock_header(header_descriptor)
    table = create_table(header)

    # Action
    new_row = {"id": 1, "name": "Alice"}
    table.additem(new_row)

    # Assertion
    assert new_row in table.rows
    assert len(table.rows) == 1

def test_additem_success_unique_constraint_met():
    """Test that a row is successfully added when the unique constraint is met."""
    # Setup: Existing row satisfies the constraint
    existing_row = {"id": 1, "name": "Alice"}
    header_descriptor = {
        "id": {"modifiers": []},
        "name": {"modifiers": ["unique"]}
    }
    header = create_mock_header(header_descriptor)
    table = create_table(header, [existing_row])

    # Action: Add a new, unique item
    new_row = {"id": 2, "name": "Bob"}
    table.additem(new_row)

    # Assertion
    assert new_row in table.rows
    assert len(table.rows) == 2

def test_additem_failure_unique_violation():
    """Test that ValueError is raised when a unique constraint is violated."""
    # Setup: Existing row sets the constraint
    existing_row = {"id": 1, "name": "Alice"}
    header_descriptor = {
        "id": {"modifiers": []},
        "name": {"modifiers": ["unique"]}
    }
    header = create_mock_header(header_descriptor)
    table = create_table(header, [existing_row])

    # Action: Attempt to add a duplicate name
    duplicate_row = {"id": 2, "name": "Alice"}

    # Assertion
    with pytest.raises(ValueError) as excinfo:
        table.additem(duplicate_row)

    # Check the error message content (optional, but good practice)
    assert "Alice is not unique: name" in str(excinfo.value)
    # Ensure the row was NOT added
    assert len(table.rows) == 1

def test_additem_failure_multiple_violations():
    """Test behavior when multiple constraints might be checked (though the function stops on the first)."""
    # Note: The current implementation checks constraints sequentially, but since the function
    # relies on iteration, we ensure the error occurs regardless of the violation location.
    
    # Setup: Two existing rows, making 'id' unique and 'name' unique
    header_descriptor = {
        "id": {"modifiers": ["unique"]},
        "name": {"modifiers": ["unique"]}
    }
    header = create_mock_header(header_descriptor)
    table = create_table(header, [{"id": 1, "name": "Alice"}])

    # Action: Attempt to add a duplicate ID (ID 1 exists)
    duplicate_id_row = {"id": 1, "name": "Bob"}

    # Assertion
    with pytest.raises(ValueError) as excinfo:
        table.additem(duplicate_id_row)

    # Check the error message content
    assert "1 is not unique: id" in str(excinfo.value)
    assert len(table.rows) == 1
