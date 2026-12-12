import copy
import pytest
import ljson.base.mem
import ljson.base.generic
# Assuming ljson.data and ljson.item_meg are available or can be mocked/simulated
# Since the provided test uses these, we assume a minimal definition or mock setup is acceptable
# For robustness, we define minimal placeholders if they aren't imported globally
try:
    from ljson.data import data
    from ljson.item_meg import item_meg
except ImportError:
    # Mocking necessary objects if they aren't available in the test environment
    data = {"id": 1, "name": "Test"}
    item_meg = {"id": 2, "name": "New Item"}


def setup_table(header_descriptor, existing_rows=[]):
    """Helper function to initialize a Table."""
    header = ljson.base.generic.Header(header_descriptor)
    table = ljson.base.mem.Table(header, existing_rows)
    return table

def test_additem_success_no_constraints():
    """Test adding an item when no uniqueness constraints are defined."""
    # Define a header without unique modifiers
    header_descriptor = {"id": {}, "name": {}}
    table = setup_table(header_descriptor)
    
    new_row = {"id": 3, "name": "Alice"}
    
    # Should not raise an exception
    table.additem(new_row)
    
    assert len(table.rows) == 1
    assert new_row in table.rows[0]


def test_additem_success_unique_constraint_met():
    """Test adding an item when a unique constraint exists, but the value is new."""
    
    # Setup initial state
    existing_rows = [{"id": 1, "name": "Bob"}]
    
    # Define a header where 'name' must be unique
    header_descriptor = {
        "id": {}, 
        "name": {"modifiers": ["unique"]}
    }
    table = setup_table(header_descriptor, existing_rows)
    
    # Attempt to add a new unique item
    new_row = {"id": 2, "name": "Charlie"}
    
    # Should not raise an exception
    table.additem(new_row)
    
    assert len(table.rows) == 2
    assert new_row in table.rows[1]


def test_additem_failure_uniqueness_violated():
    """Test that ValueError is raised when adding an item with a duplicate unique value."""
    
    # Setup initial state
    # Existing row has name "Bob"
    existing_rows = [{"id": 1, "name": "Bob"}]
    
    # Define a header where 'name' must be unique
    header_descriptor = {
        "id": {}, 
        "name": {"modifiers": ["unique"]}
    }
    table = setup_table(header_descriptor, existing_rows)
    
    # Attempt to add a duplicate item ("Bob")
    duplicate_row = {"id": 2, "name": "Bob"}
    
    with pytest.raises(ValueError) as excinfo:
        table.additem(duplicate_row)
        
    # Check the error message content
    assert "Value name is not unique: Bob" in str(excinfo.value)
    
    # Ensure the row was NOT added
    assert len(table.rows) == 1


def test_additem_success_multiple_columns_unique():
    """Test adding an item where multiple columns are unique, but the row is valid."""
    
    # Setup initial state
    existing_rows = [{"id": 1, "name": "A"}]
    
    # Define a header where 'id' and 'name' must be unique
    header_descriptor = {
        "id": {"modifiers": ["unique"]}, 
        "name": {"modifiers": ["unique"]}
    }
    table = setup_table(header_descriptor, existing_rows)
    
    # Attempt to add a new item
    new_row = {"id": 2, "name": "B"}
    
    # Should not raise an exception
    table.additem(new_row)
    
    assert len(table.rows) == 2
