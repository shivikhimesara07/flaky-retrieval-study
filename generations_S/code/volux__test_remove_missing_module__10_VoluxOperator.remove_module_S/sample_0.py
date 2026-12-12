import pytest
from unittest.mock import MagicMock
import uuid
from volux.operator import VoluxOperator
# Assuming VoluxModule is needed for type context, even if we mock it minimally
# Since the original code structure implies VoluxModule is available, we define a proxy.
class MockVoluxModule:
    def __init__(self, name, attr_name):
        self._module_name = name
        self._module_attr = attr_name
        self.UUID = uuid.uuid4()

# We need a controlled instance of the operator for testing
@pytest.fixture
def vlx():
    # We initialize a fresh operator instance for each test
    return VoluxOperator()

# Helper function to set up the internal state of the operator
def setup_operator_state(operator, modules_to_add):
    """Adds modules to the operator's internal modules dictionary for testing."""
    # Note: In a real scenario, vlx.add_module handles this, but here we simulate it.
    for module in modules_to_add:
        operator.modules[module.UUID] = module

class Test_VoluxOperator_remove_module:

    def test_remove_single_existing_module_successfully(self, vlx):
        """
        Test that a module is removed from the internal structure
        and the corresponding attribute is deleted from the operator.
        """
        # 1. Setup
        test_module = MockVoluxModule(name="TestMod", attr_name="test_attr")
        setup_operator_state(vlx, [test_module])

        # Ensure the attribute exists before removal
        assert hasattr(vlx, test_module._module_attr)

        # 2. Execution
        vlx.remove_module(test_module)

        # 3. Assertions
        # Check that the module is no longer in the values of the modules dictionary
        assert test_module not in vlx.modules.values()
        # Check that the attribute has been removed from the operator instance
        assert not hasattr(vlx, test_module._module_attr)

    def test_remove_module_raises_error_if_not_loaded(self, vlx):
        """
        Test that removing a module not present in the system raises AttributeError.
        """
        # 1. Setup
        unloaded_module = MockVoluxModule(name="UnloadedMod", attr_name="unloaded_attr")
        # The operator's modules dictionary is empty (or does not contain this module)

        # 2. Execution & Assertion
        with pytest.raises(AttributeError) as excinfo:
            vlx.remove_module(unloaded_module)

        # Check the error message content
        assert "module 'UnloadedMod' not loaded!" in str(excinfo.value)

    def test_remove_one_module_among_many(self, vlx):
        """
        Test that removing one module does not affect the state of other loaded modules.
        """
        # 1. Setup
        module_to_remove = MockVoluxModule(name="TargetMod", attr_name="target_attr")
        module_to_keep = MockVoluxModule(name="KeeperMod", attr_name="keeper_attr")

        # Pre-check: Ensure all modules exist and their attributes are set
        assert module_to_remove in vlx.modules.values()
        assert hasattr(vlx, module_to_keep._module_attr)

        # Add them to the operator's internal state
        setup_operator_state(vlx, [module_to_remove, module_to_keep])

        # 2. Execution
        vlx.remove_module(module_to_remove)

        # 3. Assertions
        # Check removal success for the target
        assert module_to_remove not in vlx.modules.values()
        assert not hasattr(vlx, module_to_remove._module_attr)

        # Check that the keeper module and its attribute remain intact
        assert module_to_keep in vlx.modules.values()
        assert hasattr(vlx, module_to_keep._module_attr)

    def test_remove_module_handles_non_module_object_input(self, vlx):
        """
        Test robustness: If a non-module object (e.g., an integer) is passed,
        the check `module in self.modules.values()` should fail, leading to
        the `AttributeError` based on the input object's properties.
        (This assumes the input object has a `_module_name` attribute, which is a strong assumption,
        but necessary to trigger the existing error path.)
        """
        # If we pass a simple integer, it won't have _module_name.
        # If we pass an object without the required attributes, the test will likely fail the internal
        # logic (e.g., if we try to access module._module_name).
        # We test the path where the object is not found in the values list.
        
        # Create a dummy object that looks like a module but is not registered
        dummy_object = MagicMock()
        dummy_object._module_name = "Dummy"

        # Since it's not registered in vlx.modules, it should raise the AttributeError
        with pytest.raises(AttributeError) as excinfo:
            vlx.remove_module(dummy_object)

        assert "module 'Dummy' not loaded!" in str(excinfo.value)
