import ljson.base.mem
import ljson.base.generic
import copy
import pytest

# --- Mocking dependencies used in existing tests ---
# Since we are generating a unit test file and not the full project,
# we must define the necessary mock data structures used in the examples.
# In a real project, these would be imported from .data.

# Mock data structure (a sample row)
item_meg = {"age": 25, "name": "susan", "lname": "smith"}

# Mock descriptor (base definition)
header_descriptor = {
    "age": {"type": "int", "modifiers": []},
    "name": {"type": "str", "modifiers": []},
    "lname": {"type": "str", "modifiers": []}
}

# Mock initial rows (data)
data = [
    {"age": 10, "name": "bob", "lname": "jones"},
    {"age": 20, "name": "alice", "lname": "wonder"},
]
# ----------------------------------------------------


def test_additem_success_non_unique():
    """Tests that a row is added successfully when no unique constraints are violated."""
    # Setup: Base table with no constraints
    header = ljson.base.generic.Header(header_descriptor)
    table = ljson.base.mem.Table(header, data)

    # The row we are adding (must not violate any constraints)
    new_row = {"age": 30, "name": "charlie", "lname": "brown"}

    # Action
    table.additem(new_row)

    # Assertion: Check if the row was appended
    assert len(table.rows) == 3
    assert new_row in table.rows

def test_additem_success_on_empty_table():
    """Tests that a row is added successfully when the table is initially empty."""
    # Setup: Empty table
    header = ljson.base.generic.Header(header_descriptor)
    table = ljson.base.mem.Table(header, [])

    # Action
    new_row = {"age": 1, "name": "solo", "lname": "star"}
    table.additem(new_row)

    # Assertion
    assert len(table.rows) == 1
    assert new_row in table.rows

def test_additem_failure_unique_violation():
    """Tests that adding a row fails with ValueError if a unique constraint is violated."""
    import copy
    
    # Setup: Modify header to enforce uniqueness on 'name'
    header_descriptor_ = copy.copy(header_descriptor)
    header_descriptor_["name"]["modifiers"] = ["unique"]
    
    # Initialize table with existing data (which contains "bob")
    header = ljson.base.generic.Header(header_descriptor_)
    table = ljson.base.mem.Table(header, data)

    # The violating row (using "bob" which already exists)
    violating_row = {"age": 99, "name": "bob", "lname": "new"}

    # Action & Assertion: Expect ValueError
    with pytest.raises(ValueError) as excinfo:
        table.additem(violating_row)

    # Check the error message content (optional, but good practice)
    assert "is not unique: bob" in str(excinfo.value)

def test_additem_failure_unique_violation_on_different_column():
    """Tests uniqueness constraint violation on a different column ('lname')."""
    import copy

    # Setup: Modify header to enforce uniqueness on 'lname'
    header_descriptor_ = copy.copy(header_descriptor)
    header_descriptor_["lname"]["modifiers"] = ["unique"]

    # Initialize table with existing data (which contains "jones")
    header = ljson.base.generic.Header(header_descriptor_)
    table = ljson.base.mem.Table(header, data)

    # The violating row (using "jones" which already exists)
    violating_row = {"age": 99, "name": "newbie", "lname": "jones"}

    # Action & Assertion: Expect ValueError
    with pytest.raises(ValueError) as excinfo:
        table.additem(violating_row)
    
    # Check the error message content
    assert "is not unique: lname" in str(excinfo.value)
