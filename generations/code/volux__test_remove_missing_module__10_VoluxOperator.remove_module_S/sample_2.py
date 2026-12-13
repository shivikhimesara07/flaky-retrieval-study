import pytest
import volux
from typing import Any, Dict

# --- Mocking Classes ---

# We need a mock VoluxModule that supports the attributes used in remove_module:
# 1. .UUID (used as a key in vlx.modules)
# 2. ._module_name (used in the AttributeError message)
# 3. ._module_attr (used in delattr)
class MockVoluxModule:
    def __init__(self, module_name: str, module_attr: str, uuid: Any):
        self._module_name = module_name
        self._module_attr = module_attr
        self.UUID = uuid

    # We don't need the functional methods (get/set) for this test, 
    # but keeping the structure similar is helpful.
    def get(self):
        pass
    def set(self, value):
        pass

# We need a mock VoluxOperator to control the state of self.modules precisely
class MockVoluxOperator(volux.VoluxOperator):
    def __init__(self):
        # Initialize the state similar to the real one
        self.modules: Dict[Any, MockVoluxModule] = {}
        self.permissions = {}
        self.connections = {}
        self.threads = []
        self.running = False
        # We do NOT call super().__init__ because we need to control self.modules manually
        # to ensure the initial state is empty/controlled for testing.
        
    def add_module(self, module):
        # A mock implementation of add_module for testing purposes
        if not hasattr(module, 'UUID'):
            raise TypeError("Mock module requires UUID")
        if module.UUID in self.modules:
            raise RuntimeError("Module already exists")
        
        self.modules[module.UUID] = module
        
        # Manually set the attribute on the operator instance, mimicking the real behavior
        setattr(self, module._module_attr, module)


# --- Test Fixture ---

@pytest.fixture
def setup_vlx():
    """Provides a clean MockVoluxOperator instance."""
    return MockVoluxOperator()

@pytest.fixture
def mock_module_a():
    """Provides a standard mock module instance."""
    return MockVoluxModule(
        module_name="ModuleA",
        module_attr="module_a",
        uuid=12345
    )

@pytest.fixture
def mock_module_b():
    """Provides another standard mock module instance."""
    return MockVoluxModule(
        module_name="ModuleB",
        module_attr="module_b",
        uuid=67890
    )

# --- Tests ---

def test_remove_module_success(setup_vlx, mock_module_a):
    """
    Test case where a module is successfully removed, and internal state changes.
    """
    vlx = setup_vlx
    
    # 1. Setup: Add the module to the operator's state
    vlx.add_module(mock_module_a)
    assert mock_module_a in vlx.modules.values()
    
    # Ensure the attribute exists before removal
    assert hasattr(vlx, mock_module_a._module_attr)
    
    # 2. Execution: Remove the module
    vlx.remove_module(mock_module_a)
    
    # 3. Assertions: Check post-removal state
    
    # Check if the module is removed from the dictionary
    assert mock_module_a.UUID not in vlx.modules
    
    # Check if the attribute was deleted from the operator instance
    assert not hasattr(vlx, mock_module_a._module_attr)

def test_remove_module_does_not_fail_on_empty_modules(setup_vlx):
    """
    Test case where the operator has no modules (besides potentially the core one, 
    which we bypass by using MockVoluxOperator), ensuring it handles the initial state gracefully 
    when attempting to remove a non-existent module.
    """
    vlx = setup_vlx
    
    # Create a module instance that was never added
    non_existent_module = MockVoluxModule(
        module_name="GhostModule",
        module_attr="ghost",
        uuid=99999
    )
    
    # Expect AttributeError
    with pytest.raises(AttributeError) as excinfo:
        vlx.remove_module(non_existent_module)
    
    # Check the error message content
    assert "module 'GhostModule' not loaded!" in str(excinfo.value)

def test_remove_module_handles_multiple_modules(setup_vlx, mock_module_a, mock_module_b):
    """
    Test that removing one module does not affect the state of others.
    """
    vlx = setup_vlx
    
    # 1. Setup: Add both modules
    vlx.add_module(mock_module_a)
    vlx.add_module(mock_module_b)
    
    # Check initial state
    assert len(vlx.modules) == 2
    assert hasattr(vlx, mock_module_a._module_attr)
    assert hasattr(vlx, mock_module_b._module_attr)
    
    # 2. Execution: Remove Module A
    vlx.remove_module(mock_module_a)
    
    # 3. Assertions: Check state after removal
    assert len(vlx.modules) == 1
    assert mock_module_a.UUID not in vlx.modules
    assert not hasattr(vlx, mock_module_a._module_attr)
    
    # Ensure Module B is still present and intact
    assert mock_module_b.UUID in vlx.modules
    assert hasattr(vlx, mock_module_b._module_attr)


def test_remove_module_raises_attributeerror_if_module_not_loaded(setup_vlx, mock_module_a):
    """
    Test case where the provided module object is not in the operator's internal registry.
    """
    vlx = setup_vlx
    # Create a duplicate module instance (same attributes, different object)
    unregistered_duplicate = MockVoluxModule(
        module_name="ModuleA",
        module_attr="module_a",
        uuid=mock_module_a.UUID
    )
    
    # We only added mock_module_a. The duplicate instance is not in vlx.modules.values().
    
    # Expect AttributeError
    with pytest.raises(AttributeError) as excinfo:
        vlx.remove_module(unregistered_duplicate)

    # Check the error message content
    assert "module 'ModuleA' not loaded!" in str(excinfo.value)
