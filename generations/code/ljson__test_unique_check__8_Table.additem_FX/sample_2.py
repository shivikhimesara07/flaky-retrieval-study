import copy
import pytest
from ljson.base.mem import Table
from ljson.base.generic import Header

# Helper function to set up a basic table for testing
def setup_table(initial_rows, header_descriptor, unique_field=None):
    data_ = copy.copy(initial_rows)
    header_descriptor_ = copy.copy(header_descriptor)

    if unique_field and unique_field in header_descriptor_:
        header_descriptor_[unique_field]["modifiers"] = ["unique"]

    header = Header(header_descriptor_)
    table = Table(header, data_)
    return table

# --- Test Cases ---

def test_additem_success_no_unique_constraint():
    """
    Tests that additem succeeds when no unique constraints are present.
    """
    initial_rows = [{"a": 1}, {"a": 2}]
    header_descriptor = {"a": {"type": "int"}}
    table = setup_table(initial_rows, header_descriptor)
    
    new_row = {"a": 3}
    table.additem(new_row)
    
    assert len(table.rows) == 3
    assert table.rows[-1] == new_row

def test_additem_success_unique_field_not_conflicted():
    """
    Tests that additem succeeds when a unique constraint exists, but the value is new.
    """
    # Initial row has name 'Alice'
    initial_rows = [{"name": "Alice", "age": 30}]
    header_descriptor = {"name": {"type": "str"}, "age": {"type": "int"}}
    
    # Set 'name' as unique
    table = setup_table(initial_rows, header_descriptor, unique_field="name")
    
    new_row = {"name": "Bob", "age": 25}
    table.additem(new_row)
    
    assert len(table.rows) == 2
    assert table.rows[-1] == new_row

def test_additem_failure_unique_constraint_violation():
    """
    Tests that additem raises ValueError when the unique constraint is violated.
    """
    # Initial row has name 'Alice'
    initial_rows = [{"name": "Alice", "age": 30}]
    header_descriptor = {"name": {"type": "str"}, "age": {"type": "int"}}
    
    # Set 'name' as unique
    table = setup_table(initial_rows, header_descriptor, unique_field="name")
    
    # Attempt to add a row with the same name
    conflicting_row = {"name": "Alice", "age": 40}

    with pytest.raises(ValueError) as excinfo:
        table.additem(conflicting_row)
        
    assert "is not unique" in str(excinfo.value)
    assert "name" in str(excinfo.value)
    
    # Ensure the table size did not change
    assert len(table.rows) == 1

def test_additem_success_empty_table():
    """
    Tests that additem works correctly when the table is initially empty.
    """
    initial_rows = []
    header_descriptor = {"a": {"type": "int"}}
    table = setup_table(initial_rows, header_descriptor)
    
    new_row = {"a": 10}
    table.additem(new_row)
    
    assert len(table.rows) == 1
    assert table.rows[0] == new_row

def test_additem_multiple_fields_success():
    """
    Tests adding a row with multiple fields and ensuring successful addition.
    """
    initial_rows = []
    header_descriptor = {"f1": {"type": "str"}, "f2": {"type": "int"}}
    table = setup_table(initial_rows, header_descriptor)
    
    new_row = {"f1": "data", "f2": 123}
    table.additem(new_row)
    
    assert len(table.rows) == 1
    assert table.rows[-1] == new_row
