import pytest
from unittest.mock import MagicMock, patch
import uuid
import sys
import types

# --- Mocking Dependencies ---
# Since we cannot rely on the full `volux` environment, we define minimal mocks
# that satisfy the type hints and dependencies required by VoluxOperator.

class MockVoluxBroker:
    """A mock object representing the broker dependency."""
    pass

class MockVoluxModule:
    """A base class for testing modules, mimicking the necessary structure."""
    def __init__(self, module_name="Test Module", module_attr="test_attr"):
        self._module_name = module_name
        self._module_attr = module_attr
        self.UUID = uuid.UUID('12345678-1234-5678-1234-567812345678')
        self.val = 0

    def get(self):
        return self.val

    def set(self, new_val):
        self.val = new_val

    def _loaded(self):
        pass

class MockVoluxOperator:
    """A mock representation of VoluxOperator for testing."""
    def __init__(self):
        # We need a mock broker for the constructor setup
        self.broker = MockVoluxBroker()
        self.modules = {}
        self.permissions = {}
        self.connections = {}
        self.threads = []
        self.running = False
        # We must manually set the module attribute needed by the target method
        self.test_attr = None

    # Paste the target method here (or import it if running in a real module structure)
    def add_module(
        self,
        module,
        req_permissions=[],
        check_module_repeats=True,
        overwrite_attributes=False,
    ):
        # Note: The original method relies on `self.validate_module(module)`
        # We must mock/implement this validation check to prevent external dependency errors.
        if not isinstance(module, MockVoluxModule):
             # Simulate the TypeError raise from the original code
             raise TypeError("module must be a subclass of VoluxModule")

        if check_module_repeats is True:
            loaded_module_types = [type(m) for m in self.modules.values()]
            if (
                type(module) in loaded_module_types
            ):
                # Simulate logging behavior
                print(f"WARNING: {module._module_name} a different instance of the module '{module._module_name}' is already loaded")

        if module.UUID in self.modules.keys():
            # Simulate Exception raise
            raise Exception(
                f"this instance of module '{module._module_name}' is already loaded! [{module.UUID}]"
            )
        else:
            # 1. Set dependencies
            setattr(module, "broker", self.broker)
            setattr(module, "req_permissions", req_permissions)

            # 2. Check for UUID collision (this is the first check in the original method)
            # If we passed the check above, we proceed.

            # 3. Add module to internal state
            self.modules.update({module.UUID: module})
            self.permissions.update({module.UUID: req_permissions})

            # 4. Handle attribute collision
            if module._module_attr in dir(self):
                # Simulate logging
                print(f"WARNING: attribute '{module._module_name}' is already being used by operator")
                if overwrite_attributes is False:
                    print("WARNING: skipping...")
                elif overwrite_attributes is True:
                    print("WARNING: overwriting...")
                    setattr(self, module._module_attr, module)
            else:
                setattr(self, module._module_attr, module)

            # 5. Finalization
            module._loaded()
            print(f"INFO: module added: {module._module_name}")
            return module.UUID

# --- Test Fixtures ---

@pytest.fixture
def vlx_operator():
    """Provides a fresh instance of the VoluxOperator for each test."""
    # We must use the mock class here to ensure deterministic behavior
    return MockVoluxOperator()

@pytest.fixture
def test_module():
    """Provides a fresh, standard test module."""
    return MockVoluxModule(module_name="TestModule", module_attr="test_attr")


# --- Test Suite ---

class Test_VoluxOperator_add_module:
    
    def test_successful_module_addition(self, vlx_operator, test_module):
        """Test case 1: A new module is successfully added and state is updated."""
        
        permissions = ["read_temp", "write_log"]
        
        returned_uuid = vlx_operator.add_module(
            test_module, 
            req_permissions=permissions
        )

        # Assertions on return value
        assert isinstance(returned_uuid, uuid.UUID)
        assert returned_uuid == test_module.UUID

        # Assertions on internal state update
        assert test_module.UUID in vlx_operator.modules
        assert vlx_operator.permissions[test_module.UUID] == permissions
        
        # Assertions on module state after binding
        assert getattr(test_module, "broker") is vlx_operator.broker
        assert getattr(test_module, "req_permissions") == permissions

    def test_add_module_raises_typeerror_for_non_module(self, vlx_operator):
        """Test case 2: Non-module objects raise TypeError."""
        with pytest.raises(TypeError, match="module must be a subclass of MockVoluxModule"):
            vlx_operator.add_module(vlx_operator)
        
        with pytest.raises(TypeError):
            vlx_operator.add_module(object())

    def test_uuid_collision_raises_exception(self, vlx_operator, test_module):
        """Test case 3: Attempting to add an instance with a pre-existing UUID raises an Exception."""
        
        # 1. Add the module successfully (establishing the UUID)
        vlx_operator.add_module(test_module)
        
        # 2. Create a second module with the exact same UUID
        duplicate_module = MockVoluxModule(module_name="Duplicate", module_attr="duplicate_attr")
        duplicate_module.UUID = test_module.UUID

        # 3. Attempt to add the duplicate
        with pytest.raises(Exception, match=f"this instance of module 'Duplicate' is already loaded! \[{test_module.UUID}]"):
            vlx_operator.add_module(duplicate_module)

    @patch('builtins.print')
    def test_type_collision_logs_warning(self, mock_print, vlx_operator):
        """Test case 4: Adding a module of the same type logs a warning."""
        
        # 1. Create the first module
        mod1 = MockVoluxModule(module_name="TypeA", module_attr="test_attr")
        vlx_operator.add_module(mod1)
        
        # 2. Create the second module of the same type
        mod2 = MockVoluxModule(module_name="TypeB", module_attr="test_attr")
        
        # 3. Add the second module
        vlx_operator.add_module(mod2)

        # 4. Check if the warning was logged (we check for the warning message)
        mock_print.assert_any_call(
            "WARNING: TypeB a different instance of the module 'TypeB' is already loaded"
        )
        
        # 5. Ensure both instances were added successfully
        assert len(vlx_operator.modules) == 2
        assert mod2.UUID in vlx_operator.modules

    def test_attribute_collision_no_overwrite(self, vlx_operator, test_module):
        """Test case 5: If an attribute exists on the operator, and overwrite=False, the module is added, but the attribute is NOT set on the operator."""
        
        # 1. Pre-populate the operator with the attribute
        vlx_operator.test_attr = "InitialValue"
        
        # 2. Add the module, setting overwrite_attributes=False
        vlx_operator.add_module(test_module, overwrite_attributes=False)

        # 3. Check the module's state
        assert getattr(test_module, "broker") is vlx_operator.broker
        
        # 4. Check the operator's state: the attribute should still hold the initial value
        assert vlx_operator.test_attr == "InitialValue"
        
        # 5. Check that the module instance was NOT set as the attribute
        assert vlx_operator.test_attr is not test_module

    @patch('builtins.print')
    def test_attribute_collision_overwrite(self, mock_print, vlx_operator, test_module):
        """Test case 6: If an attribute exists on the operator, and overwrite=True, the module is added and the attribute IS set on the operator."""
        
        # 1. Pre-populate the operator with the attribute
        initial_value = "OldValue"
        vlx_operator.test_attr = initial_value
        
        # 2. Add the module, setting overwrite_attributes=True
        vlx_operator.add_module(test_module, overwrite_attributes=True)

        # 3. Check the warning message
        mock_print.assert_any_call(
            "WARNING: attribute 'TestModule' is already being used by operator, overwriting..."
        )
        
        # 4. Check the operator's state: the attribute should now point to the new module instance
        assert vlx_operator.test_attr is test_module
        
        # 5. Check that the module was added successfully
        assert test_module.UUID in vlx_operator.modules
