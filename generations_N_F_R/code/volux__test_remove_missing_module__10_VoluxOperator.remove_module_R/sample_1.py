import pytest
from volux.operator import VoluxOperator
from unittest.mock import MagicMock

# --- Helper classes to mimic VoluxModule structure ---
# We need an object that has UUID, _module_name, and _module_attr
class MockModule:
    def __init__(self, name, uuid_val):
        self._module_name = name
        self.UUID = uuid_val
        self._module_attr = f'module_{name}'

# --- Fixture setup ---
@pytest.fixture
def vlx():
    """Provides a fresh VoluxOperator instance."""
    return VoluxOperator()

@pytest.fixture
def mock_module():
    """Provides a base MockModule object."""
    return MockModule("test_mod", "test_uuid")

# --- Tests ---

def test_remove_module_success(vlx, mock_module):
    """
    Test case where the module is successfully removed from the operator.
    """
    # Setup: Manually inject the module to simulate a successful 'add_module' state
    vlx.modules[mock_module.UUID] = mock_module
    
    # Verify initial state
    assert mock_module.UUID in vlx.modules
    
    # Action
    vlx.remove_module(mock_module)
    
    # Assert 1: Module is removed from the dictionary
    assert mock_module.UUID not in vlx.modules
    
    # Assert 2: The corresponding attribute on the operator was deleted
    # We check if the attribute exists (delattr removes it)
    with pytest.raises(AttributeError):
        # This checks if the attribute 'module_test_mod' was successfully removed from vlx
        getattr(vlx, 'module_test_mod')

def test_remove_module_not_found(vlx, mock_module):
    """
    Test case where the provided module was never loaded, raising AttributeError.
    """
    # Ensure the module is *not* in the modules dictionary
    assert mock_module.UUID not in vlx.modules

    # Action & Assertion: Expect AttributeError
    with pytest.raises(AttributeError) as excinfo:
        vlx.remove_module(mock_module)

    # Verify the error message content
    expected_message = f"module '{mock_module._module_name}' not loaded!"
    assert expected_message in str(excinfo.value)
