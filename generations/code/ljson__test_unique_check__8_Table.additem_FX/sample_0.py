import copy
import pytest
from ljson.base.mem import Table
from ljson.base.generic import Header

# Minimal setup to replicate the environment used in the provided examples
# We define dummy structures for data and descriptor, mimicking the external dependencies
# in the original test suite.
header_descriptor = {
    "age": {"type": "int"},
    "name": {"type": "str"},
    "lname": {"type": "str"},
}

# Simple data structure (list of dictionaries)
data = [
    {"age": 1, "name": "Alice", "lname": "Smith"}
]

# Item meg (a sample row)
item_meg = {"age": 2, "name": "Bob", "lname": "Jones"}


def test_additem_success_no_constraints():
    """
    Tests that a row is successfully added when no unique constraints are present.
    """
    # Setup header with no unique constraints
    header_descriptor_ = copy.copy(header_descriptor)
    header = Header(header_descriptor_)
    
    # Initialize table with existing data
    data_ = copy.copy(data)
    table = Table(header, data_)

    # Add the new item
    table.additem(item_meg)

    # Assert the row count increased
    assert len(table.rows) == 2
    assert item_meg in table.rows


def test_additem_success_unique_constraint_met():
    """
    Tests that a row is successfully added when the unique constraint is satisfied 
    (i.e., the value for the unique field is new).
    """
    # Setup header with 'name' being unique
    header_descriptor_ = copy.copy(header_descriptor)
    header_descriptor_["name"]["modifiers"] = ["unique"]
    header = Header(header_descriptor_)

    # Initialize table with existing data
    # Existing row has name "Alice"
    data_ = copy.copy(data) 
    table = Table(header, data_)

    # New item has name "Bob", which is unique
    item_new = {"age": 2, "name": "Bob", "lname": "Jones"}

    # Add the new item
    table.additem(item_new)

    # Assert the row count increased
    assert len(table.rows) == 2
    assert item_new in table.rows


def test_additem_failure_unique_constraint_violation():
    """
    Tests that ValueError is raised when a unique constraint is violated.
    """
    # Setup header with 'name' being unique
    header_descriptor_ = copy.copy(header_descriptor)
    header_descriptor_["name"]["modifiers"] = ["unique"]
    header = Header(header_descriptor_)

    # Initialize table with existing data (Name: "Alice")
    data_ = copy.copy(data)
    table = Table(header, data_)

    # Attempt to add an item that violates uniqueness (Name: "Alice")
    item_duplicate = {"age": 3, "name": "Alice", "lname": "Brown"}

    with pytest.raises(ValueError) as e:
        table.additem(item_duplicate)

    # Check the error message content
    assert "Value Alice is not unique: name" in str(e.value)


def test_additem_mixed_constraints():
    """
    Tests that multiple columns are checked for uniqueness and success is maintained 
    if all constraints are met.
    """
    header_descriptor_ = copy.copy(header_descriptor)
    header_descriptor_["age"]["modifiers"] = ["unique"] # Age must be unique
    header_descriptor_["name"]["modifiers"] = ["unique"] # Name must be unique
    header = Header(header_descriptor_)

    # Initial data: Age 1, Name "Alice"
    data_ = copy.copy(data) 
    table = Table(header, data_)

    # New item: Age 2 (unique), Name "Bob" (unique)
    item_new = {"age": 2, "name": "Bob", "lname": "Jones"}

    table.additem(item_new)

    assert len(table.rows) == 2
    assert item_new in table.rows
