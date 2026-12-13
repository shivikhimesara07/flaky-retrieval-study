import ljson.base.mem
import ljson.base.generic
import copy
import pytest

# Assuming these are available in the test environment, as per the provided examples
# In a real scenario, these would come from a specific test module (.data)
# We define dummy objects/data structures here for completeness if they weren't provided.
# For this exercise, we assume the necessary imports from a fictional '.data' file.
class DummyData:
    data = [
        {"id": 1, "name": "Alice"},
        {"id": 2, "name": "Bob"},
    ]
    header_descriptor = {
        "id": {"type": "int"},
        "name": {"type": "str"},
    }
    item_meg = {"id": 3, "name": "Charlie"}

data = DummyData.data
header_descriptor = DummyData.header_descriptor
item_meg = DummyData.item_meg


def setup_table(initial_rows=None, unique_field=None):
    """Helper function to set up a Table instance."""
    header_descriptor_ = copy.deepcopy(header_descriptor)
    if unique_field:
        # Ensure the specified field has the 'unique' modifier
        if unique_field in header_descriptor_:
            header_descriptor_[unique_field]["modifiers"] = ["unique"]

    header = ljson.base.generic.Header(header_descriptor_)
    table = ljson.base.mem.Table(header, initial_rows if initial_rows is not None else [])
    return table


def test_additem_success_non_unique_constraint():
    """
    Test that additem successfully appends a row when there are no
    uniqueness constraints or they are satisfied.
    """
    # Setup a table without any uniqueness constraints
    table = setup_table()
    
    # Define a new item
    new_item = {"id": 3, "name": "Charlie"}

    initial_row_count = len(table.rows)
    
    # Action
    table.additem(new_item)

    # Assertion
    assert len(table.rows) == initial_row_count + 1
    assert table.rows[-1] == new_item


def test_additem_success_unique_constraint_satisfied():
    """
    Test that additem successfully appends a row when the unique constraint
    is present but the value is unique in the existing rows.
    """
    # 1. Setup table with a unique constraint on 'id'
    table = setup_table(initial_rows=[{"id": 1, "name": "A"}] , unique_field="id")

    # 2. Define a new item with a unique ID
    new_item = {"id": 2, "name": "B"}
    
    initial_row_count = len(table.rows)

    # Action
    table.additem(new_item)

    # Assertion
    assert len(table.rows) == initial_row_count + 1
    assert table.rows[-1] == new_item


def test_additem_failure_unique_constraint_violation():
    """
    Test that additem raises ValueError when attempting to add a row
    with a value that violates an existing unique constraint.
    """
    # 1. Setup table with a unique constraint on 'name'
    # Initial row has 'Alice'
    table = setup_table(initial_rows=[{"id": 1, "name": "Alice"}], unique_field="name")

    # 2. Define a new item that duplicates 'Alice'
    duplicate_item = {"id": 2, "name": "Alice"}

    # Action & Assertion
    with pytest.raises(ValueError) as excinfo:
        table.additem(duplicate_item)

    # Check the error message content
    assert "is not unique" in str(excinfo.value)
    assert "name" in str(excinfo.value)
    assert "Alice" in str(excinfo.value)

def test_additem_success_on_empty_table_with_unique_constraints():
    """
    Test that additem succeeds when the table is empty, even if constraints exist.
    """
    # Setup table with a unique constraint on 'id'
    table = setup_table(initial_rows=[], unique_field="id")

    # Define the first item
    first_item = {"id": 10, "name": "Initial"}
    
    initial_row_count = len(table.rows)
    
    # Action
    table.additem(first_item)

    # Assertion
    assert len(table.rows) == initial_row_count + 1
    assert table.rows[-1] == first_item
