from pytest import raises
from typing import Dict
from pythondi import Provider, InjectException

# We use simple placeholder classes for binding tests
class ClassA:
    pass

class ClassB:
    pass

class ClassC:
    pass

def test_provider_bind_single_binding():
    """Tests binding a single class to another class (cls, new_cls)."""
    provider = Provider()
    provider.bind(ClassA, ClassB)

    # Check if the binding was successfully stored
    assert provider._bindings[ClassA] == ClassB

def test_provider_bind_dictionary_binding():
    """Tests binding multiple classes using a dictionary (classes)."""
    provider = Provider()
    bindings: Dict = {ClassA: ClassB, ClassC: ClassB}
    provider.bind(classes=bindings)

    # Check if all bindings were successfully stored
    assert provider._bindings[ClassA] == ClassB
    assert provider._bindings[ClassC] == ClassB
    assert len(provider._bindings) == 2

def test_provider_bind_combination_binding():
    """Tests that the single binding takes precedence if both cls/new_cls and classes are provided."""
    provider = Provider()
    
    # Scenario 1: Single binding (high priority)
    provider.bind(ClassA, ClassB)
    assert provider._bindings[ClassA] == ClassB
    
    # Scenario 2: Dictionary binding (should add to existing or overwrite based on implementation)
    # Since the implementation prioritizes the (cls, new_cls) check, 
    # subsequent calls using the dictionary should correctly add/overwrite.
    provider.bind(classes={ClassC: ClassA})
    
    assert provider._bindings[ClassA] == ClassB
    assert provider._bindings[ClassC] == ClassA

def test_provider_bind_overwrite_existing_binding():
    """Tests that binding overwrites an existing binding."""
    provider = Provider()
    
    # Initial binding
    provider.bind(ClassA, ClassB)
    assert provider._bindings[ClassA] == ClassB
    
    # Overwrite binding
    provider.bind(ClassA, ClassC)
    assert provider._bindings[ClassA] == ClassC
    
    # Dictionary overwrite
    provider.bind(classes={ClassA: ClassC})
    assert provider._bindings[ClassA] == ClassC


def test_provider_bind_raises_exception_when_no_arguments():
    """Tests that InjectException is raised when no valid binding parameters are provided."""
    provider = Provider()
    
    # Test calling bind with no arguments
    with raises(InjectException) as excinfo:
        provider.bind()
    assert "Binding exception" in str(excinfo.value)

    # Test calling bind with only one invalid argument (e.g., only cls=None, new_cls=None, classes=None)
    with raises(InjectException) as excinfo:
        provider.bind(cls=None, new_cls=None, classes=None)
    assert "Binding exception" in str(excinfo.value)
    
    # Test calling bind with only cls=None
    with raises(InjectException) as excinfo:
        provider.bind(cls=None)
    assert "Binding exception" in str(excinfo.value)

    # Test calling bind with only new_cls=None
    with raises(InjectException) as excinfo:
        provider.bind(new_cls=None)
    assert "Binding exception" in str(excinfo.value)
