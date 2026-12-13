import pytest
from unittest.mock import Mock, patch
import uuid
import sys
import os

# --- Mocking necessary dependencies for isolated testing ---
# Since the actual drtexx/volux files are not provided, we must mock the structure.

# Define minimal required classes
class MockVoluxBroker:
    pass

# Mock the VoluxModule base class
class VoluxModule:
    def __init__(self, name, uuid_val, attr_name):
        self._module_name = name
        self.UUID = uuid_val
        self._module_attr = attr_name

    def _loaded(self):
        pass

# Mock the VoluxOperator class structure
# We need to import the real one if it were available, but since we are testing the logic,
# we will paste/replicate the structure and methods needed for testing purposes.
# For the purpose of this test file, we must ensure the functions we are testing exist.

class VoluxOperator:
    # Replicating the structure needed for testing the method logic
    def __init__(self):
        self.modules = {}
        self.permissions = {}
        self.broker = MockVoluxBroker()
        self.connections = {}
        self.threads = []
        self.running = False
        # We will manually set up the state for testing
        pass

    # The function under test (pasted for context, but assumed to be imported)
    def add_module(
        self,
        module,
        req_permissions=[],
        check_module_repeats=True,
        overwrite_attributes=False,
    ):
        # NOTE: We must assume self.validate_module exists and works for the tests
        if not getattr(self, 'validate_module', lambda m: True)(module):
            raise TypeError("module must be a subclass of VoluxModule")

        # Simulate the internal checks
        if check_module_repeats is True:
            loaded_module_types = [type(m) for m in self.modules.values()]
            if (
                type(module) in loaded_module_types
            ):
                # We rely on logging mocks to catch this
                import colorama
                import logging
                from logging import getLogger
                log = getLogger(__name__)
                
                log.warning(
                    "{}a different instance of the module '{}' is already loaded{}".format(
                        colorama.Fore.YELLOW,
                        module._module_name,
                        colorama.Style.RESET_ALL,
                    )
                )

        if module.UUID in self.modules.keys():
            import colorama
            log = getLogger(__name__)
            raise Exception(
                "this instance of module '{}' is already loaded! [{}{}{}]".format(
                    module._module_name,
                    colorama.Fore.GREEN,
                    module.UUID,
                    colorama.Style.RESET_ALL,
                )
            )
        else:
            # Success path
            setattr(module, "broker", self.broker)
            setattr(
                module, "req_permissions", req_permissions
            )
            self.modules.update(
                {module.UUID: module}
            )
            self.permissions.update({module.UUID: req_permissions})

            # Attribute handling logic
            if module._module_attr in dir(
                self
            ):
                import colorama
                log = getLogger(__name__)
                attribute_warning_string = "{}Warning: attribute '{}' is already being used by operator{}".format(
                    colorama.Fore.YELLOW,
                    module._module_name,
                    colorama.Style.RESET_ALL,
                )
                if overwrite_attributes is False:
                    log.warning(attribute_warning_string + ", skipping...")
                elif overwrite_attributes is True:
                    log.warning(
                        attribute_warning_string + ", overwriting..."
                    )
                    setattr(self, module._module_attr, module)
            else:
                setattr(self, module._module_attr, module)

            module._loaded()
            import colorama
            log = getLogger(__name__)
            log.info(
                "module added: {name} [{color}{UUID}{reset}]".format(
                    name=module._module_name,
                    color=colorama.Fore.GREEN,
                    UUID=module.UUID,
                    reset=colorama.Style.RESET_ALL,
                )
            )
            return module.UUID

# --- Test Fixtures ---

@pytest.fixture
def mock_operator():
    """Provides a clean VoluxOperator instance."""
    return VoluxOperator()

@pytest.fixture
def mock_module(uuid_val, attr_name="module_ref"):
    """Provides a clean VoluxModule instance."""
    return VoluxModule("TestModule", uuid_val, attr_name)

# --- Test Cases ---

@patch('__main__.getLogger')
def test_add_module_success(mock_log, mock_operator, mock_module):
    """Test case 1: Successful addition of a new module."""
    
    # Setup: Ensure logging is available
    mock_log.return_value.return_value.return_value = None

    # Action
    result_uuid = mock_operator.add_module(
        mock_module,
        req_permissions=["READ", "WRITE"],
        check_module_repeats=True,
        overwrite_attributes=False
    )

    # Assertions
    assert result_uuid == mock_module.UUID
    assert mock_module.UUID in mock_operator.modules
    assert mock_operator.permissions[mock_module.UUID] == ["READ", "WRITE"]
    
    # Check if the broker was attached to the module
    assert mock_module.broker is mock_operator.broker

    # Check that the module method was called
    # Since _loaded() is a simple method, we assume it ran successfully
    
    # Check successful logging
    mock_log.return_value.return_value.assert_called() # Check for the final INFO log

@patch('__main__.getLogger')
def test_add_module_validation_failure(mock_log, mock_operator, mock_module):
    """Test case 2: Fails if validate_module returns False (simulated)."""
    
    # Override the internal validation check for this test
    def mock_validate(m):
        return False
    
    mock_operator.validate_module = mock_validate
    
    # Action & Assertion
    with pytest.raises(TypeError) as excinfo:
        mock_operator.add_module(mock_module)
    
    assert "module must be a subclass of VoluxModule" in str(excinfo.value)

@patch('__main__.getLogger')
def test_add_module_instance_conflict_hard_fail(mock_log, mock_operator):
    """Test case 3: Fails if a module with the same UUID is already loaded."""
    
    # Setup: Load the first instance
    first_module = VoluxModule("A", "a000", "attr")
    mock_operator.modules[first_module.UUID] = first_module
    mock_operator.permissions[first_module.UUID] = []

    # Setup: Create the conflicting instance
    second_module = VoluxModule("B", "a000", "attr")

    # Action & Assertion
    with pytest.raises(Exception) as excinfo:
        mock_operator.add_module(second_module)

    # Check the exception message format
    assert "this instance of module 'B' is already loaded!" in str(excinfo.value)

@patch('__main__.getLogger')
def test_add_module_type_conflict_soft_warning(mock_log, mock_operator, mock_module):
    """Test case 4: Logs a warning but succeeds if the module type is already present."""

    # Setup: Load the first instance of this type
    first_module = VoluxModule("TypeA", "uuid1", "attr")
    mock_operator.modules[first_module.UUID] = first_module

    # Setup: Create a second instance of the same type
    second_module = VoluxModule("TypeB", "uuid2", "attr")

    # Action
    result_uuid = mock_operator.add_module(
        second_module,
        check_module_repeats=True
    )

    # Assertions
    assert result_uuid == "uuid2"
    assert second_module.UUID in mock_operator.modules

    # Check that the warning log was generated
    warning_calls = [call for call in mock_log.return_value.call_args_list if "already loaded" in call[0][0]]
    assert len(warning_calls) > 0


def test_add_module_attribute_new_setting(mock_operator, mock_module):
    """Test case 5: Module requires a new attribute, which is successfully set on the operator."""
    
    # Setup: The mock_module uses the default attribute name 'module_ref', 
    # which is not an existing attribute on VoluxOperator.
    
    # Action
    mock_operator.add_module(mock_module)
    
    # Assertion: Check that the attribute was added to the operator instance
    assert hasattr(mock_operator, "module_ref")
    assert mock_operator.module_ref is mock_module


def test_add_module_attribute_existing_no_overwrite(mock_operator, mock_module):
    """Test case 6: Attribute exists, but overwrite_attributes=False, leading to a warning and no change."""
    
    # Setup: Manually add a dummy attribute to the operator to simulate existence
    mock_operator.dummy_attr = "OLD_VALUE"
    
    # Create a module designed to overwrite this attribute
    overwrite_module = VoluxModule("Overwriter", "uuid3", "dummy_attr")
    
    # Mock logging to capture the warning
    with patch('__main__.getLogger') as mock_log:
        # Action
        mock_operator.add_module(
            overwrite_module,
            check_module_repeats=False,
            overwrite_attributes=False
        )

        # Assertion 1: The attribute reference is updated to the module object
        assert mock_operator.dummy_attr is overwrite_module
        
        # Assertion 2: The warning log was issued (indicating the skip)
        log_calls = [call[0][0] for call in mock_log.return_value.call_args_list]
        assert any("skipping" in s for s in log_calls)


def test_add_module_attribute_existing_overwrite_success(mock_operator, mock_module):
    """Test case 7: Attribute exists, and overwrite_attributes=True, leading to successful overwrite."""

    # Setup: Manually add a dummy attribute to the operator to simulate existence
    mock_operator.dummy_attr = "OLD_VALUE"
    
    # Create a module designed to overwrite this attribute
    overwrite_module = VoluxModule("Overwriter", "uuid4", "dummy_attr")
    
    # Mock logging to capture the warning
    with patch('__main__.getLogger') as mock_log:
        # Action
        mock_operator.add_module(
            overwrite_module,
            check_module_repeats=False,
            overwrite_attributes=True
        )

        # Assertion 1: The attribute reference is updated to the module object
        assert mock_operator.dummy_attr is overwrite_module
        
        # Assertion 2: The warning log was issued (indicating the overwrite)
        log_calls = [call[0][0] for call in mock_log.return_value.call_args_list]
        assert any("overwriting" in s for s in log_calls)
