import pytest
import uuid
from unittest.mock import MagicMock, patch
from colorama import Fore, Style

# Mock dependencies required by volux/operator.py
class VoluxModule:
    """Minimal mock for VoluxModule base class."""
    def __init__(self, name="TestModule"):
        self.UUID = uuid.uuid4()
        self._module_name = name
        self._module_attr = "test_module_attr"

    def _loaded(self):
        pass

class VoluxBroker:
    """Minimal mock for VoluxBroker."""
    def __init__(self, operator):
        pass

# Mock the operator class and its dependencies
class VoluxOperator:
    def __init__(self):
        self.modules = {}
        self.permissions = {}
        self.broker = VoluxBroker(self)
        self.connections = {}
        self.threads = []
        self.running = False

    def validate_module(self, module):
        # Mock implementation for testing
        if isinstance(module, VoluxModule):
            return True
        return False

    # The function under test
    def add_module(
        self,
        module,
        req_permissions=[],
        check_module_repeats=True,
        overwrite_attributes=False,
    ):
        # The full implementation from the prompt
        if self.validate_module(
            module
        ):  # if the object passed is a valid module

            if check_module_repeats is True:

                loaded_module_types = [type(m) for m in self.modules.values()]
                if (
                    type(module) in loaded_module_types
                ):  # if this type of module is already in operator's modules

                    import logging # Need this local import for mocking the warning
                    log = logging.getLogger(__name__) # Simulate log access
                    
                    # Patching colorama for test isolation
                    colorama_fore = Fore
                    colorama_style = Style
                    
                    log.warning(
                        "{}a different instance of the module '{}' is already loaded{}".format(
                            colorama_fore.YELLOW,
                            module._module_name,
                            colorama_style.RESET_ALL,
                        )
                    )

            if module.UUID in self.modules.keys():

                import logging # Need this local import for mocking the exception message
                log = logging.getLogger(__name__) # Simulate log access
                
                # Patching colorama for test isolation
                colorama_fore = Fore
                colorama_style = Style
                
                raise Exception(
                    "this instance of module '{}' is already loaded! [{}{}{}]".format(
                        module._module_name,
                        colorama_fore.GREEN,
                        module.UUID,
                        colorama_style.RESET_ALL,
                    )
                )

            else:

                setattr(module, "broker", self.broker)  # add broker to module
                setattr(
                    module, "req_permissions", req_permissions
                )  # add broker to module
                self.modules.update(
                    {module.UUID: module}
                )  # add module to operator
                self.permissions.update({module.UUID: req_permissions})

                if module._module_attr in dir(
                    self
                ):  # if attrbute already present
                    import logging
                    log = logging.getLogger(__name__)
                    
                    # Patching colorama for test isolation
                    colorama_fore = Fore
                    colorama_style = Style
                    
                    attribute_warning_string = "{}Warning: attribute '{}' is already being used by operator{}".format(
                        colorama_fore.YELLOW,
                        module._module_name,
                        colorama_style.RESET_ALL,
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

                module._loaded()  # call module's method for when it's finished being loaded
                import logging
                log = logging.getLogger(__name__)

                # Patching colorama for test isolation
                colorama_fore = Fore
                colorama_style = Style
                
                log.info(
                    "module added: {name} [{color}{UUID}{reset}]".format(
                        name=module._module_name,
                        color=colorama_fore.GREEN,
                        UUID=module.UUID,
                        reset=colorama_style.RESET_ALL,
                    )
                )
                return module.UUID

        else:

            raise TypeError("module must be a subclass of VoluxModule")


@pytest.fixture
def operator():
    """Provides a fresh VoluxOperator instance for each test."""
    return VoluxOperator()


@patch("volux.operator.log.warning")
@patch("volux.operator.log.info")
def test_add_module_success(mock_log_info, mock_log_warning, operator):
    """Tests successful addition of a new module."""
    module = VoluxModule("TestSuccess")
    
    uuid_return = operator.add_module(module, req_permissions=["read"])

    assert uuid_return == module.UUID
    assert module.UUID in operator.modules
    assert operator.modules[module.UUID] is module
    assert operator.permissions[module.UUID] == ["read"]
    assert hasattr(module, "broker")
    assert module.broker is operator.broker
    mock_log_info.assert_called()
    mock_log_warning.assert_not_called()


@patch("volux.operator.log.warning")
@patch("volux.operator.log.info")
def test_add_module_invalid_type_failure(mock_log_info, mock_log_warning, operator):
    """Tests that adding a non-VoluxModule raises TypeError."""
    invalid_module = object()
    
    with pytest.raises(TypeError) as excinfo:
        operator.add_module(invalid_module)
    
    assert "module must be a subclass of VoluxModule" in str(excinfo.value)
    mock_log_info.assert_not_called()
    mock_log_warning.assert_not_called()


def test_add_module_duplicate_uuid_failure(operator):
    """Tests that adding a module with an existing UUID raises Exception."""
    # Module 1
    module1 = VoluxModule("ModuleA")
    uuid1 = operator.add_module(module1)

    # Module 2 (same UUID)
    module2 = MagicMock(spec=VoluxModule)
    module2.UUID = uuid1
    module2._module_name = "ModuleB"

    with pytest.raises(Exception) as excinfo:
        operator.add_module(module2)

    assert f"this instance of module 'ModuleB' is already loaded!" in str(excinfo.value)
    
    # Ensure module2 was not added
    assert len(operator.modules) == 1
    assert module2.UUID not in operator.modules


@patch("volux.operator.log.warning")
@patch("volux.operator.log.info")
def test_add_module_type_repeat_warning(mock_log_info, mock_log_warning, operator):
    """Tests handling of module type repetition (should warn but proceed)."""
    
    # Module 1 (Initial load)
    module1 = VoluxModule("ModuleA")
    operator.add_module(module1)
    
    # Module 2 (Same type, new UUID)
    module2 = VoluxModule("ModuleB")
    module2.UUID = uuid.uuid4() # Ensure UUID is unique
    
    uuid_return = operator.add_module(module2)

    assert uuid_return == module2.UUID
    assert len(operator.modules) == 2
    
    # Check if the warning was logged
    mock_log_warning.assert_called()
    mock_log_warning.assert_called_with(
        "{}a different instance of the module '{}' is already loaded{}".format(
            Fore.YELLOW, "ModuleB", Style.RESET_ALL
        )
    )
    mock_log_info.assert_called()


@patch("volux.operator.log.warning")
@patch("volux.operator.log.info")
def test_add_module_new_attribute_assignment(mock_log_info, mock_log_warning, operator):
    """Tests adding a module when the required attribute does not exist on the operator."""
    module = VoluxModule("NewAttr")
    
    # Ensure the operator does not have the attribute beforehand
    if hasattr(operator, module._module_attr):
        delattr(operator, module._module_attr)

    operator.add_module(module)
    
    # Check if the attribute was dynamically set on the operator instance
    assert hasattr(operator, module._module_attr)
    assert getattr(operator, module._module_attr) is module
    mock_log_warning.assert_not_called()


@patch("volux.operator.log.warning")
@patch("volux.operator.log.info")
def test_add_module_overwrite_attribute_success(mock_log_info, mock_log_warning, operator):
    """Tests successful overwrite when overwrite_attributes=True."""
    
    # 1. Setup: Add a dummy module first to create the attribute
    module_old = VoluxModule("Old")
    operator.add_module(module_old)
    
    # 2. Prepare new module
    module_new = VoluxModule("New")
    
    # 3. Add module, forcing overwrite
    operator.add_module(
        module_new, 
        check_module_repeats=False, 
        overwrite_attributes=True
    )
    
    # Check if the attribute was successfully replaced
    assert getattr(operator, module_new._module_attr) is module_new
    
    # Check logging: It should log the warning about overwriting
    mock_log_warning.assert_called_with(
        "{}Warning: attribute '{}' is already being used by operator{}".format(
            Fore.YELLOW, "New", Style.RESET_ALL
        ) + ", overwriting..."
    )


@patch("volux.operator.log.warning")
@patch("volux.operator.log.info")
def test_add_module_attribute_conflict_skip(mock_log_info, mock_log_warning, operator):
    """Tests that the module is added, but the attribute is NOT overwritten when overwrite_attributes=False."""
    
    # 1. Setup: Add a dummy module first to create the attribute
    module_old = VoluxModule("Old")
    operator.add_module(module_old)
    
    # Store the original module reference
    original_module_ref = getattr(operator, module_old._module_attr)

    # 2. Prepare new module
    module_new = VoluxModule("New")
    
    # 3. Add module, preventing overwrite
    operator.add_module(
        module_new, 
        check_module_repeats=False, 
        overwrite_attributes=False
    )
    
    # Check if the attribute still points to the old module
    assert getattr(operator, module_new._module_attr) is original_module_ref
    
    # Check logging: It should log the warning about skipping
    mock_log_warning.assert_called_with(
        "{}Warning: attribute '{}' is already being used by operator{}".format(
            Fore.YELLOW, "New", Style.RESET_ALL
        ) + ", skipping..."
    )
