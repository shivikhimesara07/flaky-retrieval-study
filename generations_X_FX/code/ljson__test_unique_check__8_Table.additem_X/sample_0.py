import pytest
import copy
from ljson.base.mem import Table
from ljson.base.generic import Header
from ljson.data import data
from ljson.data import header_descriptor
from ljson.data import item_meg

def setup_table(header_descriptor_override=None, initial_rows=None):
    """Helper function to set up a Table instance."""
    data_ = copy.copy(data)
    header_descriptor_ = copy.copy(header_descriptor)

    if header_descriptor_override:
        header_descriptor_.update(header_descriptor_override)

    header = Header(header_descriptor_)
    table = Table(header, initial_rows if initial_rows is not None else [])
    return table

def test_additem_success_no_uniqueness(mocker):
    """Test adding an item when no unique constraints are active."""
    # Setup: No modifiers set on any column
    table = setup_table()
    
    new_item = {"age": 30, "name": "new_user"}

    # Execute
    table.additem(new_item)

    # Assert
    assert len(table.rows) == 1
    assert table.rows[0] == new_item

def test_additem_success_with_uniqueness_ok():
    """Test adding an item when uniqueness constraints exist but the value is new."""
    # Setup: Make 'name' unique
    unique_descriptor = {"name": {"modifiers": ["unique"]}}
    table = setup_table(header_descriptor_override=unique_descriptor)
    
    # Initial item
    table.additem(item_meg) # item_meg has name="Chris"

    # New item with unique name
    new_item = {"age": 25, "name": "Alice"}

    # Execute
    table.additem(new_item)

    # Assert
    assert len(table.rows) == 2
    assert table.rows[1] == new_item

def test_additem_failure_unique_violation():
    """Test that adding an item with a duplicate unique value raises ValueError."""
    # Setup: Make 'name' unique
    unique_descriptor = {"name": {"modifiers": ["unique"]}}
    table = setup_table(header_descriptor_override=unique_descriptor)
    
    # Initial item (e.g., name="Chris")
    table.additem(item_meg)

    # Attempt to add an item with a duplicate unique value
    duplicate_item = {"age": 12, "name": "Chris", "lname": "Griffin"}

    # Execute and Assert
    with pytest.raises(ValueError) as excinfo:
        table.additem(duplicate_item)
    
    assert "Value name is not unique: Chris" in str(excinfo.value)
    # Ensure the table size did not increase
    assert len(table.rows) == 1

def test_additem_success_empty_row():
    """Test adding an empty row (should succeed if no unique checks are triggered)."""
    table = setup_table()
    empty_row = {}

    # Execute
    table.additem(empty_row)

    # Assert
    assert len(table.rows) == 1
    assert table.rows[0] == {}

def test_additem_failure_when_header_checks_fail(mocker):
    """
    Test that if header.check_data fails, additem propagates the error.
    (Mocker is used here to simulate header validation failure).
    """
    # Setup
    table = setup_table()
    
    # Mock check_data to raise an error
    mock_check_data = mocker.patch.object(table.header, 'check_data', side_effect=TypeError("Bad Data"))

    new_item = {"age": "not_a_number"}

    # Execute and Assert
    with pytest.raises(TypeError, match="Bad Data"):
        table.additem(new_item)
    
    # Ensure row was not added
    assert len(table.rows) == 0
