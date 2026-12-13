import pytest
from unittest.mock import MagicMock
from volux.operator import VoluxOperator

# --- Mocking necessary dependencies for isolated testing ---

# Mock VoluxModule structure
class MockModule:
    def __init__(self, name, uuid, attr_name):
        self._module_name = name
        self.UUID = uuid
        self._module_attr = attr_name

# Helper function to set up the operator state for a test
def setup_operator(modules_to_add=None):
    op = VoluxOperator()
    if modules_to_add:
        for mod in modules_to_add:
            # We must simulate the internal state change that add_module would cause
            op.modules[mod.UUID] = mod
            # Simulate setting the attribute on the operator instance
            setattr(op, mod.UUID, mod) # Mocking the attribute existence for completeness
    return op

# --- Test Suite ---

class TestVoluxOperatorRemoveModule:
    """
    Tests for VoluxOperator.remove_module
    """

    def test_successful_module_removal(self):
        """
        Test that a module is successfully removed from the operator's state.
        """
        # 1. Setup
        mock_module_a = MockModule("ModA", "uuid-a", "mod_a_attr")
        operator = setup_operator([mock_module_a])

        # Check initial state
        assert mock_module_a in operator.modules.values()
        assert hasattr(operator, mock_module_a.UUID) # Check the attribute exists before removal

        # 2. Execution
        operator.remove_module(mock_module_a)

        # 3. Verification
        # Check if the module is removed from the internal dictionary
        assert mock_module_a not in operator.modules.values()
        # Check if the attribute has been deleted from the operator instance
        assert not hasattr(operator, mock_module_a.UUID)

    def test_remove_missing_module_raises_attribute_error(self):
        """
        Test that attempting to remove a module that is not loaded raises AttributeError.
        """
        # 1. Setup
        operator = VoluxOperator()
        missing_module = MockModule("GhostMod", "uuid-ghost", "ghost_attr")

        # Check initial state (should be missing)
        assert missing_module not in operator.modules.values()

        # 2. Execution & Verification
        with pytest.raises(AttributeError) as excinfo:
            operator.remove_module(missing_module)

        # Check the error message matches the expected format
        assert "module 'GhostMod' not loaded!" in str(excinfo.value)

    def test_removal_of_non_listed_module(self):
        """
        Test a scenario where a module object is provided, but it is not actually
        registered in the self.modules dictionary.
        """
        # 1. Setup
        operator = VoluxOperator()
        # Create a mock module that is not yet added
        unregistered_module = MockModule("Unregistered", "uuid-unreg", "unreg_attr")

        # 2. Execution & Verification
        with pytest.raises(AttributeError):
            operator.remove_module(unregistered_module)

    def test_removal_when_modules_is_empty(self):
        """
        Test behavior when the operator starts with no modules.
        """
        # 1. Setup
        operator = VoluxOperator()
        mock_module = MagicMock()

        # 2. Execution & Verification
        with pytest.raises(AttributeError):
            operator.remove_module(mock_module)
