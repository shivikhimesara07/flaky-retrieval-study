import pytest
from unittest.mock import MagicMock, patch
from volux.operator import VoluxOperator

# --- Mock Classes for testing ---

class MockModule:
    """A mock object simulating a loaded Volux module."""
    def __init__(self, uuid, name, attr):
        self.UUID = uuid
        self._module_name = name
        self._module_attr = attr

    @property
    def _module_name(self):
        return self._module_name

# Helper function to set up the operator state
def setup_operator(operator, module_to_add):
    """Loads a module into the operator's state for testing removal."""
    # Simulate the internal mechanism of add_module
    operator.modules[module_to_add.UUID] = module_to_add
    setattr(operator, module_to_add._module_attr, module_to_add)

class Test_VoluxOperator_remove_module:

    def setup_method(self):
        """Set up a fresh VoluxOperator instance before each test."""
        self.vlx = VoluxOperator()

    def test_remove_existing_module_success(self):
        """
        Tests that a module is successfully removed when it is loaded.
        Checks state changes: module removal from self.modules and attribute deletion.
        """
        # 1. Setup the module and operator state
        module_uuid = "test_uuid_123"
        module_attr_name = "TEST_MODULE_INSTANCE"
        module_to_remove = MockModule(module_uuid, "test_module", module_attr_name)

        setup_operator(self.vlx, module_to_remove)

        # Assert pre-conditions
        assert module_to_remove in self.vlx.modules.values()
        assert hasattr(self.vlx, module_attr_name)

        # 2. Execute the function under test
        self.vlx.remove_module(module_to_remove)

        # 3. Assert post-conditions
        # Check if the entry was deleted from self.modules
        assert module_to_remove not in self.vlx.modules.values()
        # Check if the attribute was deleted from the operator instance
        assert not hasattr(self.vlx, module_attr_name)

    def test_remove_missing_module_raises_attribute_error(self):
        """
        Tests that removing a module that is not loaded raises AttributeError.
        """
        # 1. Setup the missing module
        missing_module = MockModule("nonexistent_uuid", "missing_test_module", "MISSING_MODULE_ATTR")

        # Ensure the operator state is clean
        assert missing_module not in self.vlx.modules.values()

        # 2. Execute and assert exception
        with pytest.raises(AttributeError) as excinfo:
            self.vlx.remove_module(missing_module)

        # Assert the error message content
        assert "module 'missing_test_module' not loaded!" in str(excinfo.value)

    def test_remove_module_not_in_values_check(self):
        """
        Tests the logic flow: ensures the module must be present in the values() of self.modules.
        This ensures that attempting to remove a module whose UUID exists but wasn't loaded 
        (or is somehow corrupted) fails gracefully.
        """
        # Setup a module that we *know* is not registered in the values
        unknown_uuid = "ghost_uuid"
        unknown_module = MockModule(unknown_uuid, "ghost_module", "GHOST_ATTR")

        # Manually add the UUID key without adding it to the values list
        self.vlx.modules[unknown_uuid] = None 

        # Execute and assert failure
        with pytest.raises(AttributeError) as excinfo:
            self.vlx.remove_module(unknown_module)
        
        assert "module 'ghost_module' not loaded!" in str(excinfo.value)

    def test_remove_module_idempotency_after_removal(self):
        """
        Tests that attempting to remove a module a second time raises AttributeError.
        """
        # 1. Setup and initial removal
        module_uuid = "idempotency_test"
        module_attr_name = "IDEMPOTENCY_MODULE"
        module_to_remove = MockModule(module_uuid, "idempotency_module", module_attr_name)
        setup_operator(self.vlx, module_to_remove)

        # First successful removal
        self.vlx.remove_module(module_to_remove)

        # Assert cleanup occurred
        assert not hasattr(self.vlx, module_attr_name)

        # 2. Attempt second removal
        with pytest.raises(AttributeError) as excinfo:
            self.vlx.remove_module(module_to_remove)

        # Assert the correct error message
        assert "module 'idempotency_module' not loaded!" in str(excinfo.value)
