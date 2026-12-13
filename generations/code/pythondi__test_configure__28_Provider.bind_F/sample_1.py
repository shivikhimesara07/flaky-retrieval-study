import typing
from typing import Optional, NoReturn

# Mock necessary components if they are not globally available in the test file scope,
# based on the provided context structure.
# In a real project setup, these would be imported from pythondi.
class InjectException(Exception):
    """Mock exception used in the function signature."""
    pass

class Provider:
    def __init__(self, cls=None, new_cls=None, classes: dict = None):
        self._bindings = {}
        if cls and new_cls:
            self._bindings[cls] = new_cls
        if classes:
            for k, v in classes.items():
                self._bindings[k] = v

    def bind(self, cls: typing.Type = None, new_cls: typing.Type = None, classes: dict = None,) -> Optional[NoReturn]:
        """Bind class to another class"""
        if cls and new_cls:
            self._bindings[cls] = new_cls
        elif classes:
            for k, v in classes.items():
                self._bindings[k] = v
        else:
            raise InjectException(msg="Binding exception")

# --- Test Cases ---

# Define dummy classes for testing
class ClassA: pass
class ClassB: pass
class ClassC: pass

def test_bind_by_cls_and_new_cls_success():
    """Tests binding a specific class to another specific class."""
    provider = Provider()
    
    # Perform the binding
    provider.bind(cls=ClassA, new_cls=ClassB)
    
    # Assert the state of the internal bindings
    assert ClassA in provider._bindings
    assert provider._bindings[ClassA] is ClassB

def test_bind_by_classes_dict_success():
    """Tests binding multiple classes using a dictionary."""
    provider = Provider()
    
    # Perform the binding
    bindings = {ClassA: ClassB, ClassC: ClassA}
    provider.bind(classes=bindings)
    
    # Assert the state of the internal bindings
    assert len(provider._bindings) == 2
    assert provider._bindings[ClassA] is ClassB
    assert provider._bindings[ClassC] is ClassA

def test_bind_overwrites_existing_cls_binding():
    """Tests if using cls/new_cls overrides a previous binding."""
    provider = Provider()
    
    # Initial binding via dictionary
    provider.bind(classes={ClassA: ClassC})
    assert provider._bindings[ClassA] is ClassC
    
    # Overwrite binding using cls/new_cls
    provider.bind(cls=ClassA, new_cls=ClassB)
    
    # Check if the binding was updated
    assert provider._bindings[ClassA] is ClassB

def test_bind_overwrites_existing_dict_binding():
    """Tests if using classes dict overwrites a previous binding."""
    provider = Provider()
    
    # Initial binding via cls/new_cls
    provider.bind(cls=ClassA, new_cls=ClassC)
    
    # Overwrite binding using classes dict
    provider.bind(classes={ClassA: ClassB})
    
    # Check if the binding was updated
    assert provider._bindings[ClassA] is ClassB

def test_bind_prevents_binding_when_no_args_are_provided():
    """Tests that an InjectException is raised when neither cls/new_cls nor classes is provided."""
    provider = Provider()
    
    # Test the failure case (all parameters are None)
    with typing.cast(typing.NoReturn, raises(InjectException)) as excinfo:
        provider.bind(cls=None, new_cls=None, classes=None)
    
    # Check the message
    assert excinfo.value.args[0] == "Binding exception"

def test_bind_prioritizes_cls_new_cls_over_classes_dict():
    """
    Tests that if cls and new_cls are provided, the dictionary binding is skipped 
    (due to the sequential if/elif structure in the function).
    """
    provider = Provider()
    
    # Prepare bindings
    cls_binding = ClassA
    new_cls_binding = ClassB
    dict_binding = {ClassA: ClassC}
    
    # The function should execute the `if cls and new_cls:` block, 
    # completely ignoring the `classes` argument.
    provider.bind(cls=cls_binding, new_cls=new_cls_binding, classes=dict_binding)

    # Assert the binding reflects the cls/new_cls argument
    assert provider._bindings[ClassA] is ClassB
    
    # Assert that the dict binding was ignored
    assert ClassC not in provider._bindings
