import pytest
from unittest.mock import MagicMock, Mock
from collections import OrderedDict

# --- Minimal necessary definitions for testing context ---
# We must define these since the original classes (LjsonTable, Header) are not provided.
# The focus is on testing the logic of Table.additem.

class LjsonTable:
    """Minimal stand-in for the base class."""
    pass

class Header:
    """Minimal stand-in for the header object."""
    def __init__(self):
        # We need a descriptor structure to hold modifiers
        self.descriptor = {}

    def check_data(self, k, v):
        """Simulates data validation. In real code, this might raise exceptions."""
        # For testing, we assume this function completes successfully unless we mock it otherwise.
        pass

class Table(LjsonTable):
    """The class under test, copied from the prompt."""
    def __init__(self, header, rows):
        self.header = header
        self.rows = rows
        self._index = 0

    def additem(self, row):
        for k, v in row.items():
            self.header.check_data(k, v)
            if ("unique" in self.header.descriptor.get(k, {}).get("modifiers", [])):
                # check if the value is unique
                values = [r.get(k) for r in self.rows]
                if v in values:
                    raise ValueError(f"Value {k} is not unique: {v}")
        self.rows.append(row)


# --- Fixtures and Tests ---

@pytest.fixture
def setup_table():
    """Fixture providing a basic setup for a Table instance."""
    # We use MagicMock for the header so we can control its behavior
    mock_header = MagicMock(spec=Header)
    
    # Initial empty rows
    empty_rows = []
    
    table = Table(mock_header, empty_rows)
    return table, mock_header

def test_additem_success_empty_table(setup_table):
    """Test adding the first row successfully."""
    table, _ = setup_table()
    
    # The header is not configured for uniqueness here, so it should pass
    new_row = {"id": 1, "name": "Alice"}
    
    try:
        table.additem(new_row)
    except ValueError as e:
        pytest.fail(f"additem raised unexpected ValueError: {e}")
    
    # Assert state change
    assert len(table.rows) == 1
    assert table.rows[0] == new_row

def test_additem_success_unique_column_pass(setup_table):
    """Test adding a row where the unique constraint is satisfied."""
    table, mock_header = setup_table()
    
    # 1. Configure header to enforce uniqueness on 'id'
    mock_header.descriptor = {
        "id": {"modifiers": ["unique", "pk"]},
        "name": {"modifiers": []}
    }
    
    # 2. Add first unique row
    first_row = {"id": 100, "name": "Bob"}
    table.additem(first_row)
    
    # 3. Add second unique row (with a different ID)
    second_row = {"id": 200, "name": "Charlie"}
    table.additem(second_row)
    
    # Assert state change
    assert len(table.rows) == 2
    assert table.rows[1] == second_row

def test_additem_failure_unique_constraint_violation(setup_table):
    """Test that adding a row violates the unique constraint and raises ValueError."""
    table, mock_header = setup_table()
    
    # 1. Configure header to enforce uniqueness on 'name'
    mock_header.descriptor = {
        "id": {"modifiers": []},
        "name": {"modifiers": ["unique"]}
    }
    
    # 2. Add the first row
    initial_row = {"id": 1, "name": "DupeName"}
    table.additem(initial_row)
    
    # 3. Attempt to add a second row with the same unique value
    duplicate_row = {"id": 2, "name": "DupeName"}
    
    # The assertion must check that the specific ValueError is raised
    with pytest.raises(ValueError) as excinfo:
        table.additem(duplicate_row)
    
    # Assert the content of the error message
    assert "Value name is not unique: DupeName" in str(excinfo.value)
    
    # Assert that the state was not changed (only one row exists)
    assert len(table.rows) == 1

def test_additem_non_unique_column_violation_passes(setup_table):
    """Test that repeating values in a non-unique column does not raise an error."""
    table, mock_header = setup_table()
    
    # 1. Configure header to enforce uniqueness on 'id'
    mock_header.descriptor = {
        "id": {"modifiers": ["unique"]},
        "name": {"modifiers": []}
    }
    
    # 2. Add first row
    first_row = {"id": 1, "name": "A"}
    table.additem(first_row)
    
    # 3. Attempt to add a second row that repeats the non-unique value ('name')
    duplicate_name_row = {"id": 2, "name": "A"}
    
    # This should succeed because 'name' is not marked unique
    try:
        table.additem(duplicate_name_row)
    except ValueError as e:
        pytest.fail(f"additem failed unexpectedly for non-unique column: {e}")

    # Assert state change
    assert len(table.rows) == 2

def test_additem_handles_missing_columns(setup_table):
    """Test that the method does not fail if the input row is missing some columns
    (assuming the missing columns are not mandatory/unique)."""
    table, mock_header = setup_table()

    # Configure header to enforce uniqueness only on 'id'
    mock_header.descriptor = {
        "id": {"modifiers": ["unique"]},
        "age": {"modifiers": []}
    }

    # Row missing 'age'
    partial_row = {"id": 1, "name": "Test"}
    
    # This should pass
    table.additem(partial_row)
    
    assert len(table.rows) == 1
    assert "age" not in table.rows[0]

def test_additem_handles_empty_row_input(setup_table):
    """Test behavior when an empty dictionary is passed as a row."""
    table, _ = setup_table()
    empty_row = {}
    
    # No checks are performed, so it should append the empty row successfully
    try:
        table.additem(empty_row)
    except Exception as e:
        pytest.fail(f"additem failed unexpectedly with empty row: {e}")

    assert len(table.rows) == 1
    assert table.rows[0] == {}
