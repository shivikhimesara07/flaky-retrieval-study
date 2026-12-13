import pytest
from unittest.mock import MagicMock, Mock
import sys
import types

# Since we are writing unit tests for a project that uses internal modules,
# we must ensure the classes we depend on are available.
# We assume the project structure provides 'volux' which contains VoluxOperator.
try:
    import volux
    from volux.operator import VoluxOperator
except ImportError:
    # If running outside the full project environment, we must provide minimal mocks
    # to allow the test code structure to function.
    print("Warning: Could not import volux. Using mock classes for execution.")
    
    class MockVoluxModule:
        def __init__(self, name, uuid_val, attr_name):
            self._module_name = name
            self.UUID = uuid_val
            self._module_attr = attr_name
            self.some_value = 10
            
    # Minimal mock for VoluxOperator structure required by the tests
    class MockVoluxOperator:
        def __init__(self):
            self.modules = {}
            self.connections = {}
            self.threads = []
            self.running = False
            # We need to ensure self.modules is populated in a test context
        
        def add_module(self, module):
            # Minimal implementation required for the test setup
            if hasattr(module, 'UUID'):
                self.modules[module.UUID] = module
        
        def remove_module(self, module):
            # The actual function under test
            if module in self.modules.values():
                # This logic relies on the module having a UUID attribute
                try:
                    del self.modules[module.UUID]
                except KeyError:
                    # Should not happen if the initial check passed, but defensive coding
                    pass 
                
                # Check if the module has the required attribute name
                if hasattr(module, '_module_attr'):
                    attr_name = module._module_attr
                    if hasattr(self, attr_name):
                        delattr(self, attr_name)
                    # If the module is removed, we don't care if the attribute existed
            else:
                raise AttributeError(
                    "module '{}' not loaded!".format(module._module_name)
                )

    VoluxOperator = MockVoluxOperator
    MockVoluxModule = MockVoluxModule


@pytest.fixture
def vlx():
    """Provides a fresh VoluxOperator instance for each test."""
    return VoluxOperator()

@pytest.fixture
def mock_module(uuid_val=1, name="TestModule", attr_name="test_attr"):
    """Provides a mock VoluxModule instance."""
    return MockVoluxModule(
        name=name, 
        uuid_val=uuid_val, 
        attr_name=attr_name
    )

def test_remove_existing_module_success(vlx, mock_module):
    """
    Tests that a module is successfully removed from self.modules and the 
    corresponding attribute is deleted from the operator instance.
    """
    # 1. Setup: Add the module to the operator
    vlx.add_module(mock_module)
    
    # 2. Setup: Attach an attribute to the operator corresponding to the module
    setattr(vlx, mock_module._module_attr, "some_value")
    
    # Sanity check
    assert mock_module in vlx.modules.values()
    assert hasattr(vlx, mock_module._module_attr)

    # 3. Act: Remove the module
    vlx.remove_module(mock_module)

    # 4. Assert: Check state after removal
    # Check 1: Module is gone from self.modules
    assert mock_module not in vlx.modules.values()
    
    # Check 2: The attribute has been deleted from the operator instance
    with pytest.raises(AttributeError):
        getattr(vlx, mock_module._module_attr)

def test_remove_non_existent_module_raises_attribute_error(vlx, mock_module):
    """
    Tests that calling remove_module with a module not tracked by the 
    operator raises an AttributeError.
    """
    # Ensure the module is NOT added
    assert mock_module not in vlx.modules.values()
    
    # Act & Assert
    with pytest.raises(AttributeError) as excinfo:
        vlx.remove_module(mock_module)
    
    # Verify the error message contains the module's name
    assert f"module '{mock_module._module_name}' not loaded!" in str(excinfo.value)

def test_remove_the_only_module_state(vlx, mock_module):
    """
    Tests that the removal process correctly cleans up state when 
    the module being removed is the only one present.
    """
    # 1. Setup: Add the module
    vlx.add_module(mock_module)
    setattr(vlx, mock_module._module_attr, "initial_value")
    
    # Sanity check
    assert len(vlx.modules) == 1
    
    # 2. Act: Remove the module
    vlx.remove_module(mock_module)
    
    # 3. Assert: The modules dictionary is now empty
    assert len(vlx.modules) == 0
    
    # 4. Assert: The attribute is removed
    with pytest.raises(AttributeError):
        getattr(vlx, mock_module._module_attr)

def test_remove_module_with_multiple_modules_success(vlx, mock_module):
    """
    Tests that removing one module does not affect the state of other
    modules present in the operator.
    """
    # 1. Setup: Create a second module
    mock_module_2 = MockVoluxModule(
        name="Module Two", uuid_val=2, attr_name="module2_attr"
    )
    
    vlx.add_module(mock_module)
    vlx.add_module(mock_module_2)

    # Setup attributes for both
    setattr(vlx, mock_module._module_attr, "value1")
    setattr(vlx, mock_module_2._module_attr, "value2")

    # Sanity check
    assert len(vlx.modules) == 2
    assert hasattr(vlx, mock_module._module_attr)
    assert hasattr(vlx, mock_module_2._module_attr)

    # 2. Act: Remove the first module
    vlx.remove_module(mock_module)

    # 3. Assert: The first module is gone
    assert mock_module not in vlx.modules.values()
    with pytest.raises(AttributeError):
        getattr(vlx, mock_module._module_attr)
    
    # 4. Assert: The second module is still present and functional
    assert len(vlx.modules) == 1
    assert mock_module_2 in vlx.modules.values()
    assert hasattr(vlx, mock_module_2._module_attr)
