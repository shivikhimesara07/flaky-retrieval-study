import ljson.base.mem
import ljson.base.generic
import copy
import pytest
from collections import OrderedDict

# Helper function to create a mock header with specific descriptors
def create_mock_header(descriptors):
    # LjsonTable expects a Header object, which usually wraps a descriptor dict.
    # Since we don't have the full ljson.base.generic implementation,
    # we simulate the necessary structure needed for additem.
    class MockHeader:
        def __init__(self, descriptors):
            self.descriptor = descriptors

        def check_data(self, k, v):
            # We assume data checking succeeds unless specifically testing a different constraint.
            # For these tests, we assume check_data is successful.
            pass

    return MockHeader(descriptors)


def test_additem_basic_success():
    # Setup: No constraints, simple data
    header = create_mock_header({"name": {}, "age": {}})
    table = ljson.base.mem.Table(header, [])
    
    row1 = {"name": "Alice", "age": 30}
    row2 = {"name": "Bob", "age": 25}

    # Action 1
    table.additem(row1)
    assert len(table.rows) == 1
    assert table.rows[0] == row1

    # Action 2
    table.additem(row2)
    assert len(table.rows) == 2
    assert table.rows[1] == row2


def test_additem_uniqueness_success():
    # Setup: 'name' is unique, 'age' is not.
    header_descriptor = {
        "name": {"modifiers": ["unique"]},
        "age": {"modifiers": []}
    }
    header = create_mock_header(header_descriptor)
    
    # Initial data that satisfies the constraint
    initial_rows = [{"name": "Charlie", "age": 40}]
    table = ljson.base.mem.Table(header, initial_rows)

    # Attempt to add a unique item (Name: "David")
    new_row = {"name": "David", "age": 20}
    
    table.additem(new_row)
    
    assert len(table.rows) == 2
    assert table.rows[1] == new_row


def test_additem_uniqueness_failure():
    # Setup: 'name' is unique.
    header_descriptor = {
        "name": {"modifiers": ["unique"]},
        "age": {"modifiers": []}
    }
    header = create_mock_header(header_descriptor)
    
    # Initial data
    initial_rows = [{"name": "Eve", "age": 50}]
    table = ljson.base.mem.Table(header, initial_rows)

    # Attempt to add a duplicate item (Name: "Eve")
    duplicate_row = {"name": "Eve", "age": 30}

    # Action & Assertion
    with pytest.raises(ValueError) as excinfo:
        table.additem(duplicate_row)

    assert "is not unique: Eve" in str(excinfo.value)


def test_additem_multiple_constraints_success():
    # Setup: Multiple fields are unique
    header_descriptor = {
        "id": {"modifiers": ["unique"]},
        "serial": {"modifiers": ["unique"]},
        "description": {"modifiers": []}
    }
    header = create_mock_header(header_descriptor)
    table = ljson.base.mem.Table(header, [])

    # Add 1
    row1 = {"id": 1, "serial": "A", "description": "Desc1"}
    table.additem(row1)

    # Add 2 (must be unique from row 1)
    row2 = {"id": 2, "serial": "B", "description": "Desc2"}
    table.additem(row2)
    
    assert len(table.rows) == 2
    assert table.rows[0] == row1
    assert table.rows[1] == row2


def test_additem_multiple_constraints_failure():
    # Setup: 'id' and 'serial' are unique.
    header_descriptor = {
        "id": {"modifiers": ["unique"]},
        "serial": {"modifiers": ["unique"]},
        "data": {"modifiers": []}
    }
    header = create_mock_header(header_descriptor)
    
    # Initial data
    initial_rows = [{"id": 1, "serial": "A", "data": "X"}]
    table = ljson.base.mem.Table(header, initial_rows)

    # Attempt to add a duplicate ID
    duplicate_row = {"id": 1, "serial": "B", "data": "Y"}

    # Action & Assertion
    with pytest.raises(ValueError) as excinfo:
        table.additem(duplicate_row)

    assert "id is not unique: 1" in str(excinfo.value)


def test_additem_no_uniqueness_check_for_non_unique_field():
    # Setup: 'age' is NOT unique, but 'name' is.
    header_descriptor = {
        "name": {"modifiers": ["unique"]},
        "age": {"modifiers": []}
    }
    header = create_mock_header(header_descriptor)
    
    # Initial data
    initial_rows = [{"name": "Charlie", "age": 30}]
    table = ljson.base.mem.Table(header, initial_rows)

    # Attempt to add a row that duplicates the AGE, but not the NAME
    # This should succeed because 'age' is not marked unique.
    duplicate_age_row = {"name": "David", "age": 30}

    # Action
    table.additem(duplicate_age_row)

    # Assertion
    assert len(table.rows) == 2


def test_additem_empty_initial_table_success():
    # Setup: 'name' is unique
    header_descriptor = {"name": {"modifiers": ["unique"]}}
    header = create_mock_header(header_descriptor)
    table = ljson.base.mem.Table(header, [])

    # Action
    new_row = {"name": "First"}
    table.additem(new_row)

    # Assertion
    assert len(table.rows) == 1
    assert table.rows[0] == new_row
