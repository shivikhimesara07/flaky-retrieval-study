import pytest
from unittest.mock import MagicMock, patch
import sys
import os

# Add the parent directory to the path to allow import of volux modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import necessary components
from volux.operator import VoluxOperator
# We need mock classes for dependencies
from volux.module import VoluxModule 
# We need a stand-in for VoluxBroker since it's initialized in the constructor
class MockVoluxBroker:
    pass

# --- Setup Fixtures ---

@pytest.fixture
def mock_module_factory():
    """A factory function to create mock modules."""
    def create_mock_module(uuid, module_name, attr_name="custom_attr"):
        m = MagicMock(spec=VoluxModule)
        m.UUID = uuid
        m._module_name = module_name
        m._module_attr = attr_name
        m.some_method.return_value = True
        return m
    return create_mock_module

@pytest.fixture
def setup_operator(mock_module_factory):
    """Initializes a VoluxOperator instance, overriding dependencies if necessary."""
    
    # We need to patch the constructor initialization which sets up internal state
    # We will manually create the operator and its dependencies for controlled testing
    
    # Create a minimal broker mock
    broker_mock = MockVoluxBroker()
    
    # Manually instantiate the operator to control the internal state (especially the broker)
    operator = VoluxOperator()
    operator.broker = broker_mock
    
    # Reset modules and permissions state just in case the default constructor ran
    operator.modules = {}
    operator.permissions = {}
    
    return operator

@pytest.fixture
def mock_module(mock_module_factory):
    """Provides a standard mock module instance."""
    return mock_module_factory(uuid="test-uuid-123", module_name="TestModule")


# --- Tests ---

@patch('volux.operator.log')
def test_add_module_success(mock_log, setup_operator, mock_module):
    """Test successful addition of a new module."""
    operator = setup_operator
    
    # Action
    added_uuid = operator.add_module(mock_module)
    
    # Assertions
    assert added_uuid == "test-uuid-123"
    assert mock_module in operator.modules.values()
    assert operator.permissions["test-uuid-123"] == []
    
    # Check that the module received the broker and permissions
    assert getattr(mock_module, "broker") is operator.broker
    assert getattr(mock_module, "req_permissions") == []
    
    # Check logging
    mock_log.info.assert_called_once()
    
@patch('volux.operator.log')
def test_add_module_with_permissions(mock_log, setup_operator, mock_module):
    """Test successful addition of a module requiring permissions."""
    operator = setup_operator
    permissions = ["READ", "WRITE"]
    
    # Action
    added_uuid = operator.add_module(mock_module, req_permissions=permissions)
    
    # Assertions
    assert added_uuid == "test-uuid-123"
    assert operator.permissions["test-uuid-123"] == permissions
    
    # Check that the module received the permissions
    assert getattr(mock_module, "req_permissions") == permissions

@patch('volux.operator.log')
def test_add_module_uuid_collision_raises_exception(mock_log, setup_operator, mock_module):
    """Test when the module instance UUID already exists (Instance check)."""
    operator = setup_operator
    
    # Pre-add a module with the same UUID
    duplicate_module = mock_module
    duplicate_module.UUID = "test-uuid-123" # Ensure UUID matches
    operator.add_module(duplicate_module)
    
    # Re-add the same module instance
    with pytest.raises(Exception) as excinfo:
        operator.add_module(mock_module)
        
    # Check the exception message content
    assert "this instance of module 'TestModule' is already loaded!" in str(excinfo.value)
    
    # Ensure no second module was added
    assert len(operator.modules) == 1

@patch('volux.operator.log')
def test_add_module_type_repetition_warns(mock_log, setup_operator, mock_module):
    """
    Test when a module of the same type is loaded (Type check).
    This should log a warning but still proceed if UUID is unique.
    """
    operator = setup_operator
    
    # Create a second module of the EXACT same type (which is the class of mock_module)
    # Note: We simulate this by creating a new mock object but keeping the same class structure.
    
    # 1. Load the first one
    first_module = mock_module
    operator.add_module(first_module)
    
    # 2. Create a second instance of the same type
    second_module = MagicMock(spec=mock_module._class_)
    second_module.UUID = "new-uuid-456"
    second_module._module_name = "TestModule"
    second_module._module_attr = "custom_attr"
    
    # Action
    added_uuid = operator.add_module(second_module)
    
    # Assertions
    assert added_uuid == "new-uuid-456"
    assert len(operator.modules) == 2
    
    # Check that the warning log was called
    mock_log.warning.assert_called_once()
    # The warning message should contain "a different instance of the module 'TestModule' is already loaded"
    assert "TestModule" in mock_log.warning.call_args[0][0]


@patch('volux.operator.log')
def test_add_module_invalid_module_type_raises_typeerror(mock_log, setup_operator):
    """Test failure when the object passed is not a subclass of VoluxModule."""
    operator = setup_operator
    
    # Use a completely unrelated object
    invalid_module = MagicMock()
    
    with pytest.raises(TypeError) as excinfo:
        operator.add_module(invalid_module)
    
    assert "module must be a subclass of VoluxModule" in str(excinfo.value)
    assert len(operator.modules) == 0


@patch('volux.operator.log')
def test_add_module_attribute_collision_no_overwrite(mock_log, setup_operator, mock_module):
    """Test when the module attempts to set an attribute already existing on the operator, 
    and overwrite_attributes is False."""
    operator = setup_operator
    
    # Pre-set the attribute manually
    operator.existing_attr = MagicMock()
    
    # Action
    operator.add_module(mock_module, overwrite_attributes=False)
    
    # Assertions
    # The module instance should be added to the operator
    assert mock_module in operator.modules.values()
    
    # The operator's attribute should NOT have been overwritten (it should still be the existing mock)
    assert operator.existing_attr is not mock_module
    
    # Check logging
    mock_log.warning.assert_called_once()
    # Check that the warning message indicates skipping
    warning_message = mock_log.warning.call_args[0][0]
    assert "skipping..." in warning_message


@patch('volux.operator.log')
def test_add_module_attribute_collision_overwrite_success(mock_log, setup_operator, mock_module):
    """Test when the module attempts to set an attribute already existing on the operator, 
    and overwrite_attributes is True."""
    operator = setup_operator
    
    # Pre-set the attribute manually
    operator.existing_attr = MagicMock(name="original")
    
    # Action
    operator.add_module(mock_module, overwrite_attributes=True)
    
    # Assertions
    # The module instance should be added
    assert mock_module in operator.modules.values()
    
    # The operator's attribute SHOULD have been overwritten
    assert operator.existing_attr is mock_module
    
    # Check logging
    mock_log.warning.assert_called_once()
    # Check that the warning message indicates overwriting
    warning_message = mock_log.warning.call_args[0][0]
    assert "overwriting..." in warning_message
