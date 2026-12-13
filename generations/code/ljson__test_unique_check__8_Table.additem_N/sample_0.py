import pytest
from unittest.mock import MagicMock, Mock
from collections import OrderedDict

# Assuming ljson/base/mem.py structure
# Since we cannot import the actual base classes, we define necessary mocks/stubs
# that mimic the structure required by Table.
class MockHeader:
    def __init__(self):
        self.descriptor = {}

    def check_data(self, k, v):
        # A simple mock check_data that does nothing unless we force a failure
        pass

class LjsonTable:
    pass

class Table(LjsonTable):
    def __init__(self, header, rows):
        self.header = header
        self.rows = rows
        self._index = 0

    def additem(self, row):
        for k, v in row.items():
            self.header.check_data(k, v)
            if("unique" in self.header.descriptor[k]["modifiers"]):
                # check if the value is unique
                # Note: self.rows is a list of rows (dictionaries)
                values = [r[k] for r in self.rows]
                if (v in values):
                    raise ValueError("Value {} is not unique: {}".format(k, v))
        self.rows.append(row)


# --- Pytest Fixtures ---

@pytest.fixture
def mock_header_single_unique():
    """Creates a header where 'id' is unique."""
    header = MockHeader()
    header.descriptor = {
        'id': {'modifiers': ['unique', 'primary']},
        'name': {'modifiers': []}
    }
    return header

@pytest.fixture
def mock_header_no_unique():
    """Creates a header where no field is marked unique."""
    header = MockHeader()
    header.descriptor = {
        'id': {'modifiers': []},
        'name': {'modifiers': []}
    }
    return header

@pytest.fixture
def table_init_empty(mock_header_no_unique):
    """Initializes an empty table."""
    return Table(mock_header_no_unique, [])

@pytest.fixture
def table_init_populated(mock_header_single_unique):
    """Initializes a table with existing data."""
    initial_rows = [
        {'id': 1, 'name': 'Alice'},
        {'id': 2, 'name': 'Bob'}
    ]
    return Table(mock_header_single_unique, initial_rows)

# --- Tests ---

def test_additem_success_no_constraints(table_init_empty):
    """Test successful addition when no uniqueness constraints exist."""
    table = table_init_empty
    new_row = {'id': 3, 'name': 'Charlie'}
    
    # Should not raise an exception
    try:
        table.additem(new_row)
    except Exception as e:
        pytest.fail(f"additem raised an unexpected exception: {e}")

    assert len(table.rows) == 1
    assert table.rows[0] == new_row

def test_additem_success_with_unique_constraints(table_init_empty, mock_header_single_unique):
    """Test successful addition when the row is the first, satisfying uniqueness."""
    # Ensure the table is empty but the header has uniqueness defined
    table = Table(mock_header_single_unique, [])
    new_row = {'id': 100, 'name': 'First'}

    table.additem(new_row)

    assert len(table.rows) == 1
    assert table.rows[0] == new_row

def test_additem_failure_due_to_unique_violation(table_init_populated):
    """Test failure when the item violates a unique constraint."""
    table = table_init_populated # Rows 1 and 2 exist
    # Try to add a row with 'id': 1, which already exists
    duplicate_row = {'id': 1, 'name': 'Duplicate'}

    with pytest.raises(ValueError) as excinfo:
        table.additem(duplicate_row)

    # Check the error message format
    assert "is not unique" in str(excinfo.value)
    # Verify that the row was NOT added
    assert len(table.rows) == 2

def test_additem_failure_due_to_data_constraint_violation(table_init_populated):
    """Test failure when the header's check_data method raises an error (e.g., type mismatch)."""
    table = table_init_populated
    new_row = {'id': 3, 'name': 'Valid'}

    # We need to mock the header's behavior to force a check_data failure
    header = table.header
    
    def faulty_check_data(k, v):
        if k == 'id' and v == 3:
            raise TypeError("ID must be an integer.")

    header.check_data = faulty_check_data

    with pytest.raises(TypeError) as excinfo:
        table.additem(new_row)

    # Verify that the row was NOT added
    assert len(table.rows) == 2
    assert "ID must be an integer." in str(excinfo.value)

def test_additem_handles_multiple_successful_additions(mock_header_single_unique):
    """Test adding several items sequentially, ensuring all constraints are met."""
    table = Table(mock_header_single_unique, [])
    
    # 1. Add item 1 (Success)
    table.additem({'id': 1, 'name': 'A'})
    assert len(table.rows) == 1

    # 2. Add item 2 (Success)
    table.additem({'id': 2, 'name': 'B'})
    assert len(table.rows) == 2

    # 3. Attempt item 1 again (Failure)
    with pytest.raises(ValueError):
        table.additem({'id': 1, 'name': 'C'})
    
    # Check count after failure
    assert len(table.rows) == 2

    # 4. Add item 3 (Success)
    table.additem({'id': 3, 'name': 'C'})
    assert len(table.rows) == 3
