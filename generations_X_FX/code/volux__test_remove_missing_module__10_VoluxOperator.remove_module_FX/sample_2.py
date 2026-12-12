import pytest
from volux.operator import VoluxOperator
from unittest.mock import MagicMock

# Helper class to simulate a module
class MockModule:
    def __init__(self, name, uuid_val, attr_name):
        self._module_name = name
        self.UUID = uuid_val
        self._module_attr = attr_name

    @property
    def _module_name(self):
        return self._module_name

class TestVoluxOperatorRemoveModule:
    @pytest.fixture
    def setup_operator(self):
        """Fixture to provide a fresh VoluxOperator instance."""
        vlx = VoluxOperator()
        # Ensure the initial Core module exists for context, although we focus on custom modules
        return vlx

    def test_remove_existing_module_success(self, setup_operator: VoluxOperator):
        """Tests successful removal of a loaded module."""
        # 1. Setup: Create and load a test module
        module_uuid = "test_module_uuid"
        module_name = "TestModule"
        module_attr = "test_attr"
        module_to_remove = MockModule(module_name, module_uuid, module_attr)

        # Simulating the internal add_module process (which sets up the state)
        setup_operator.modules[module_uuid] = module_to_remove
        setattr(setup_operator, module_attr, "some_value")

        # Check initial state
        assert module_to_remove in setup_operator.modules.values()
        assert hasattr(setup_operator, module_attr)

        # 2. Action: Remove the module
        setup_operator.remove_module(module_to_remove)

        # 3. Assertions: Check that the module is gone and the attribute is deleted
        assert module_to_remove not in setup_operator.modules.values()
        assert module_uuid not in setup_operator.modules
        assert not hasattr(setup_operator, module_attr)

    def test_remove_missing_module_raises_attributeerror(self, setup_operator: VoluxOperator):
        """Tests that attempting to remove a module that was never loaded raises AttributeError."""
        missing_module = MockModule("Missing", "nonexistent_uuid", "attr")

        # Check initial state (module is definitely not in the values)
        assert missing_module not in setup_operator.modules.values()

        # Action & Assertion
        with pytest.raises(AttributeError) as excinfo:
            setup_operator.remove_module(missing_module)

        assert "module 'Missing' not loaded!" in str(excinfo.value)

    def test_remove_module_does_not_affect_other_modules(self, setup_operator: VoluxOperator):
        """Tests that removing one module leaves others intact."""
        # Module A (to be removed)
        module_a_uuid = "uuid_a"
        module_a = MockModule("ModuleA", module_a_uuid, "attr_a")

        # Module B (should remain)
        module_b_uuid = "uuid_b"
        module_b = MockModule("ModuleB", module_b_uuid, "attr_b")

        # Setup state
        setup_operator.modules[module_a_uuid] = module_a
        setup_operator.modules[module_b_uuid] = module_b
        setattr(setup_operator, "attr_a", 1)
        setattr(setup_operator, "attr_b", 2)

        # Action: Remove Module A
        setup_operator.remove_module(module_a)

        # Assertions:
        # 1. Module A is gone
        assert module_a not in setup_operator.modules.values()
        assert module_a_uuid not in setup_operator.modules
        assert not hasattr(setup_operator, "attr_a")

        # 2. Module B remains
        assert module_b in setup_operator.modules.values()
        assert module_b_uuid in setup_operator.modules
        assert hasattr(setup_operator, "attr_b")
        assert getattr(setup_operator, "attr_b") == 2
