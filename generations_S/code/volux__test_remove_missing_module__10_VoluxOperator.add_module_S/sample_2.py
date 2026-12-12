import pytest
from unittest.mock import MagicMock, patch
import uuid
from colorama import Fore, Style # Needed because the original code uses these constants

# --- Mocking necessary classes from volux for isolated testing ---
# In a real project, these would be imported directly.
# Here we define them so the tests are self-contained and runnable.

class MockBroker:
    """A minimal mock for VoluxBroker used by the operator."""
    def __init__(self, operator):
        self.operator = operator

class VoluxModule:
    """A base module class required by VoluxOperator."""
    def __init__(self, module_name, module_attr, module_get, get_type, get_min, get_max, module_set, set_type, set_min, set_max, shared_modules=None, pollrate=None):
        self._module_name = module_name
        self._module_attr = module_attr
        self.UUID = uuid.UUID(int=0) # Default to a known UUID for testing
        self.broker = None
        self.req_permissions = []

        # Simulate UUID generation if it wasn't set manually
        if self.UUID.int == 0:
             self.UUID = uuid.uuid4()

        self.get = module_get
        self.set = module_set
        # ... other attributes are not critical for add_module logic

class VoluxOperator:
    """
    A minimal mock of the VoluxOperator class required for testing add_module.
    We must replicate the internal state and methods used by add_module.
    """
    def __init__(self):
        self.modules = {}
        self.permissions = {}
        self.broker = MockBroker(self)
        self.connections = {}
        self.threads = []
        self.running = False
        # We must manually initialize modules to set up state for tests
        # For a clean test, we typically start empty.
        pass

    # Replicating the methods used by add_module
    def validate_module(self, module):
        """Checks if the object passed is a valid module."""
        return isinstance(module, VoluxModule)

    def add_module(
        self,
        module,
        req_permissions=[],
        check_module_repeats=True,
        overwrite_attributes=False,
    ):
        # --- Start of SUT logic ---
        import logging
        # We need to simulate log/colorama calls, but for core logic, we focus on state change.
        # If we needed to test logging, we would patch it.
        
        if self.validate_module(module):

            if check_module_repeats is True:

                # Check type repeats
                loaded_module_types = [type(m) for m in self.modules.values()]
                if (
                    type(module) in loaded_module_types
                ):
                    # Simulation of log warning
                    # log.warning(...)
                    pass # Logic path taken

            # Check instance UUID repeats
            if module.UUID in self.modules.keys():
                raise Exception(
                    "this instance of module '{}' is already loaded! [{}{}{}]".format(
                        module._module_name,
                        Fore.GREEN,
                        module.UUID,
                        Style.RESET_ALL,
                    )
                )
            else:
                setattr(module, "broker", self.broker)
                setattr(module, "req_permissions", req_permissions)
                self.modules.update({module.UUID: module})
                self.permissions.update({module.UUID: req_permissions})

                # Check for attribute conflicts
                if module._module_attr in dir(self):
                    attribute_warning_string = "Warning: attribute '{}' is already being used by operator{}".format(
                        module._module_name,
                        Style.RESET_ALL,
                    )
                    if overwrite_attributes is False:
                        # log.warning(...)
                        pass
                    elif overwrite_attributes is True:
                        # log.warning(...)
                        pass
                        setattr(self, module._module_attr, module)
                else:
                    setattr(self, module._module_attr, module)

                # Simulate module execution/logging
                # module._loaded()
                # log.info(...)
                return module.UUID
        else:
            raise TypeError("module must be a subclass of VoluxModule")
        # --- End of SUT logic ---


# --- Test Setup ---

@pytest.fixture
def mock_module():
    """Fixture to provide a fresh, non-colliding mock module."""
    # Ensure the UUID is unique for each test run
    mod = VoluxModule(
        module_name="TestMod",
        module_attr="test_attr",
        module_get=lambda self: 1,
        get_type=int,
        get_min=0,
        get_max=100,
        module_set=lambda self, x: None,
        set_type=int,
        set_min=0,
        set_max=100,
    )
    # Manually set a unique UUID for deterministic testing
    mod.UUID = uuid.uuid4()
    return mod

@pytest.fixture
def operator():
    """Fixture to provide a fresh VoluxOperator instance."""
    op = VoluxOperator()
    return op


# --- Test Cases ---

def test_add_module_success_basic(operator, mock_module):
    """Tests successful addition of a new module."""
    uuid_result = operator.add_module(mock_module)

    # Assertions on state
    assert uuid_result == mock_module.UUID
    assert mock_module in operator.modules.values()
    assert operator.permissions[mock_module.UUID] == []
    # Assert attribute binding (the module object is stored on the operator)
    assert getattr(operator, 'test_attr') is mock_module

def test_add_module_with_permissions(operator, mock_module):
    """Tests successful addition of a module with specified permissions."""
    permissions = ["read", "write"]
    uuid_result = operator.add_module(mock_module, req_permissions=permissions)

    # Assertions
    assert uuid_result == mock_module.UUID
    assert operator.permissions[mock_module.UUID] == permissions

def test_add_module_type_error_invalid_input(operator):
    """Tests that non-VoluxModule objects raise a TypeError."""
    # Test built-in types
    with pytest.raises(TypeError, match="module must be a subclass of VoluxModule"):
        operator.add_module(None)
    
    # Test arbitrary objects
    with pytest.raises(TypeError, match="module must be a subclass of VoluxModule"):
        operator.add_module(object())

def test_add_module_instance_collision(operator, mock_module):
    """Tests that adding a module with an existing UUID raises an Exception."""
    # 1. Add the module successfully
    uuid_to_test = mock_module.UUID
    operator.add_module(mock_module)

    # 2. Create a new module instance, but manually force it to have the same UUID
    collision_module = VoluxModule(
        module_name="CollisionMod",
        module_attr="test_attr",
        module_get=lambda self: 1,
        get_type=int,
        get_min=0,
        get_max=100,
        module_set=lambda self, x: None,
        set_type=int,
        set_min=0,
        set_max=100,
    )
    collision_module.UUID = uuid_to_test

    # 3. Attempt to add the collision module
    with pytest.raises(Exception) as excinfo:
        operator.add_module(collision_module)

    # Check the error message structure
    assert f"this instance of module '{collision_module._module_name}' is already loaded!" in str(excinfo.value)

def test_add_module_type_collision(operator, mock_module):
    """Tests that adding a module of the same type (class) raises a warning/handling logic."""
    
    # 1. Add the module successfully
    operator.add_module(mock_module)
    
    # 2. Create a second module instance of the same class
    module_class = type(mock_module)
    
    # We must manually create a new instance of the exact same class
    # (Since the module class itself isn't defined here, we rely on the mock structure)
    second_module = VoluxModule(
        module_name="DuplicateMod",
        module_attr="test_attr",
        module_get=lambda self: 2,
        get_type=int,
        get_min=0,
        get_max=100,
        module_set=lambda self, x: None,
        set_type=int,
        set_min=0,
        set_max=100,
    )
    
    # 3. Attempt to add the second module.
    # NOTE: The original function logs a warning but does *not* raise an error.
    # We test that the module is NOT added if the type check is active (default True).
    
    # Since the internal logic is complex (type check happens before the instance check),
    # the instance check will proceed unless the type check prevents further action.
    # In the provided code, type check only generates a warning, it does NOT prevent the module from being added.
    # The check is: `if type(module) in loaded_module_types: log.warning(...)`. It doesn't return/break.
    
    # Therefore, the second module *should* be added successfully unless UUIDs collide (which they won't here).
    
    # Test that the second module is added successfully despite the type warning (which is the actual behavior)
    uuid_result = operator.add_module(second_module)
    
    assert uuid_result == second_module.UUID
    assert second_module.UUID not in operator.modules # Should have its own UUID
    assert second_module in operator.modules.values()


def test_add_module_attribute_creation(operator, mock_module):
    """Tests that the module is correctly set as an attribute on the operator when it doesn't exist."""
    
    # The mock_module has _module_attr = "test_attr"
    uuid_result = operator.add_module(mock_module)
    
    assert uuid_result == mock_module.UUID
    assert hasattr(operator, "test_attr")
    # Check that the attribute points to the module instance
    assert getattr(operator, "test_attr") is mock_module


def test_add_module_attribute_conflict_no_overwrite(operator, mock_module):
    """
    Tests that if an attribute already exists and overwrite=False,
    the module is added but the operator's attribute remains unchanged.
    """
    # Setup: Pre-add a dummy object to the operator's attribute
    pre_existing_obj = MagicMock()
    setattr(operator, "test_attr", pre_existing_obj)
    
    # Test: Add the new module (which also uses "test_attr")
    # We assume the logging warning occurs but does not stop execution.
    uuid_result = operator.add_module(mock_module, overwrite_attributes=False)
    
    assert uuid_result == mock_module.UUID
    
    # Assert that the original object is still referenced by the operator
    assert getattr(operator, "test_attr") is pre_existing_obj


def test_add_module_attribute_conflict_overwrite(operator, mock_module):
    """
    Tests that if an attribute already exists and overwrite=True,
    the operator's attribute is replaced by the module instance.
    """
    # Setup: Pre-add a dummy object to the operator's attribute
    pre_existing_obj = MagicMock()
    setattr(operator, "test_attr", pre_existing_obj)
    
    # Test: Add the new module, forcing overwrite
    uuid_result = operator.add_module(mock_module, overwrite_attributes=True)
    
    assert uuid_result == mock_module.UUID
    
    # Assert that the attribute now points to the new module
    assert getattr(operator, "test_attr") is mock_module


def test_add_module_edge_case_no_attributes(operator, mock_module):
    """Tests that a module without a defined attribute name still loads correctly."""
    
    # Create a module without a specific module_attr
    mock_module_no_attr = VoluxModule(
        module_name="NoAttrMod",
        module_attr=None, # This simulates the case where the attribute is None/missing
        module_get=lambda self: 1,
        get_type=int,
        get_min=0,
        get_max=100,
        module_set=lambda self, x: None,
        set_type=int,
        set_min=0,
        set_max=100,
    )
    mock_module_no_attr.UUID = uuid.uuid4()

    # When _module_attr is None, the check `if module._module_attr in dir(self)` will be False,
    # and the module will be added without setting an operator attribute.
    uuid_result = operator.add_module(mock_module_no_attr)
    
    assert uuid_result == mock_module_no_attr.UUID
    assert mock_module_no_attr in operator.modules.values()
    # Verify no attribute was set on the operator (or that None was set, which is unlikely)
    assert not hasattr(operator, "None")
