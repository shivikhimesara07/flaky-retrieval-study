import pytest
from unittest.mock import Mock
from ljson.base.mem import Table

# --- Mocking necessary dependencies ---
# Since we don't have the full ljson implementation, we need to mock the Header object
# that Table relies on, especially its descriptor and check_data methods.

class MockHeader:
    """A mock header object to simulate constraints and descriptors."""
    def __init__(self, descriptor):
        self.descriptor = descriptor

    def check_data(self, key, value):
        """Simulates data validation. For testing, we assume it always passes
        unless we specifically test a constraint failure case."""
        pass

# Helper function to set up a basic Table instance
def setup_table(header_descriptor, initial_rows=None):
    """Initializes a Table instance with necessary mocks."""
    
    # 1. Create the mock header
    mock_header = MockHeader(header_descriptor)
    
    # 2. Create the table, manually injecting the mock header
    # We must temporarily override the internal structure to use our mock
    table = Table(header=mock_header)
    table.rows = initial_rows if initial_rows is not None else []
    
    return table, mock_header

# --- Test Cases ---

def test_additem_success_no_unique_constraint():
    """
    Tests that a row is successfully added when no uniqueness constraints
    are active on the relevant columns.
    """
    # Setup: No unique constraints are defined
    header_descriptor = {
        "name": {"modifiers": []},
        "age": {"modifiers": []}
    }
    table, _ = setup_table(header_descriptor)
    
    new_row = {"name": "Alice", "age": 30}
    
    table.additem(new_row)
    
    assert len(table.rows) == 1
    assert table.rows[0] == new_row

def test_additem_success_unique_constraint_met():
    """
    Tests successful addition when a unique constraint is active, and the
    new value is unique among existing rows.
    """
    # Setup: 'id' is unique
    header_descriptor = {
        "id": {"modifiers": ["unique"]},
        "name": {"modifiers": []}
    }
    
    # Initial data (Row 1)
    initial_rows = [{"id": 101, "name": "Bob"}]
    table, _ = setup_table(header_descriptor, initial_rows=initial_rows)
    
    # New row uses a unique ID (102)
    new_row = {"id": 102, "name": "Charlie"}
    
    table.additem(new_row)
    
    assert len(table.rows) == 2
    assert table.rows[1] == new_row

def test_additem_failure_unique_constraint_violation():
    """
    Tests that ValueError is raised when adding a row where the unique
    column value already exists in the table.
    """
    # Setup: 'id' is unique
    header_descriptor = {
        "id": {"modifiers": ["unique"]},
        "name": {"modifiers": []}
    }
    
    # Initial data (Row 1)
    initial_rows = [{"id": 101, "name": "Bob"}]
    table, _ = setup_table(header_descriptor, initial_rows=initial_rows)
    
    # Attempt to add a row with the same ID (101)
    with pytest.raises(ValueError) as excinfo:
        new_row = {"id": 101, "name": "Dave"}
        table.additem(new_row)
        
    # Verify the error message structure
    assert "is not unique" in str(excinfo.value)
    assert "id" in str(excinfo.value)
    assert "101" in str(excinfo.value)
    
    # Ensure the row was NOT added
    assert len(table.rows) == 1

def test_additem_failure_data_constraint_violation():
    """
    Tests that additem fails early if header validation (check_data) raises
    an exception (e.g., type or range constraint).
    """
    # Setup: 'name' has a mock constraint (we use a dedicated mock here)
    
    class ConstrainedMockHeader(MockHeader):
        def check_data(self, key, value):
            if key == "name" and value == "Invalid"):
                # Simulate a data constraint failure
                raise TypeError("Name must be a string.")

    mock_header = ConstrainedMockHeader(header_descriptor={
        "name": {"modifiers": []}
    })
    table = Table(header=mock_header)
    
    # Attempt to add a row that violates the constraint
    new_row = {"name": "Invalid"}
    
    with pytest.raises(TypeError) as excinfo:
        table.additem(new_row)
    
    assert "Name must be a string." in str(excinfo.value)
    
    # Ensure the row was NOT added
    assert len(table.rows) == 0

def test_additem_empty_table():
    """
    Tests adding the first item to an initially empty table.
    """
    # Setup: 'unique_key' is unique
    header_descriptor = {
        "unique_key": {"modifiers": ["unique"]},
        "data": {"modifiers": []}
    }
    table, _ = setup_table(header_descriptor)
    
    new_row = {"unique_key": 5, "data": "test"}
    
    table.additem(new_row)
    
    assert len(table.rows) == 1
    assert table.rows[0] == new_row
