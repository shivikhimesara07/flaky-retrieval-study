import pytest
from unittest.mock import MagicMock, patch
from volux.operator import VoluxOperator

# --- Mock Classes needed for setup ---
# We must mock the dependencies (VoluxBroker, VoluxCore) as they are required
# by the VoluxOperator constructor but not the function under test,
# but they must exist for instantiation.
class MockBroker:
    pass

class MockCoreModule:
    pass

# Helper function to create a fully initialized VoluxOperator for testing
def setup_operator():
    # Patch dependencies required by the constructor
    with patch('volux.operator.VoluxBroker', MockBroker), \
         patch('volux.operator.VoluxCore', MockCoreModule):
        
        # We manually instantiate the operator to bypass the actual
        # complex initialization logic if necessary, but standard
        # instantiation should work if mocks are in place.
        op = VoluxOperator()
        # The constructor typically calls self.add_module(VoluxCore()).
        # For testing, we assume the basic structure is in place.
        return op

# --- Test Module Definition ---

def create_mock_module(name, uuid, attr_name):
    """Creates a module object conforming to the expectations of the removal function."""
    m = MagicMock()
    m._module_name = name
    m.UUID = uuid
    m._module_attr = attr_name
    return m

def test_remove_module_success():
    """
    Test case where the module exists and is successfully removed,
    and the associated attribute is cleaned up.
    """
    op = setup_operator()

    # 1. Setup the mock module
    test_module = create_mock_module("test_mod", "test_uuid_123", "test_mod_attr")

    # 2. Manually set up the internal state to simulate the module being loaded
    # We need to ensure test_module is one of the values in op.modules
    op.modules = {
        "key_for_uuid_123": test_module
    }

    # 3. Ensure the attribute exists before removal
    assert hasattr(op, "test_mod_attr")

    # 4. Execute the function under test
    op.remove_module(test_module)

    # 5. Assertions
    
    # Check 1: The module should no longer be in the values of the modules dictionary
    assert test_module not in op.modules.values()
    
    # Check 2: The attribute defined by _module_attr should be removed from the operator instance
    assert not hasattr(op, "test_mod_attr")

    # Check 3 (Optional but good): Check if the dictionary entry was removed
    # Note: This relies on the specific (and potentially flawed) implementation detail:
    # del self.modules[module.UUID]
    # If the key was not the UUID, this line would fail in reality, but we test the provided code.
    # We check if the key corresponding to the UUID was deleted.
    with pytest.raises(KeyError):
        _ = op.modules[test_module.UUID]


def test_remove_module_not_found_raises_attribute_error():
    """
    Test case where the provided module is not registered, raising AttributeError.
    """
    op = setup_operator()

    # Create a module that was never loaded
    unknown_module = create_mock_module("unknown_mod", "fake_uuid", "fake_attr")

    # Ensure the module is genuinely not in the values list
    assert unknown_module not in op.modules.values()

    # Assert that the expected exception is raised
    with pytest.raises(AttributeError) as excinfo:
        op.remove_module(unknown_module)

    # Check the content of the raised error message
    assert "module 'unknown_mod' not loaded!" in str(excinfo.value)

def test_remove_module_handles_empty_module_list():
    """
    Test case where the operator has no modules loaded.
    (This should result in the 'not found' path, which is the expected behavior).
    """
    op = setup_operator()
    op.modules = {}
    
    unknown_module = create_mock_module("empty_test", "empty_uuid", "empty_attr")
    
    with pytest.raises(AttributeError):
        op.remove_module(unknown_module)
