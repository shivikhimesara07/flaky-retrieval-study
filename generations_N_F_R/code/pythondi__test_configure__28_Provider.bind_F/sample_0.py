from pytest import raises
from typing import Type
from pythondi import Provider, InjectException

# Define some dummy classes for testing purposes
class ClassA:
    pass

class ClassB:
    pass

def test_provider_bind_class_to_class_success():
    """Test binding a class (A) to another class (B)."""
    provider = Provider()
    
    # Act
    provider.bind(cls=ClassA, new_cls=ClassB)
    
    # Assert
    assert provider._bindings[ClassA] == ClassB

def test_provider_bind_dictionary_binding_success():
    """Test binding using a dictionary (key -> value)."""
    provider = Provider()
    
    # Act
    bindings = {'key1': ClassA, 'key2': ClassB}
    provider.bind(classes=bindings)
    
    # Assert
    assert provider._bindings['key1'] == ClassA
    assert provider._bindings['key2'] == ClassB
    assert len(provider._bindings) == 2

def test_provider_bind_precedence_class_over_dict():
    """
    Test that if cls and new_cls are provided, the dictionary binding is ignored.
    """
    provider = Provider()
    
    # Attempt to bind both ways
    # Class binding should succeed first
    provider.bind(cls=ClassA, new_cls=ClassB)
    
    # Dictionary binding is skipped due to the `if/elif` structure
    dict_bindings = {'key_override': ClassA}
    provider.bind(classes=dict_bindings) 

    # Assert the state after the first call (Class binding)
    assert provider._bindings[ClassA] == ClassB
    # Assert that the dictionary binding did NOT execute (no 'key_override' key)
    assert 'key_override' not in provider._bindings

def test_provider_bind_raises_exception_when_no_bindings_are_provided():
    """Test that bind raises InjectException if neither class/new_cls nor classes is provided."""
    provider = Provider()
    
    # Act & Assert
    with raises(InjectException) as excinfo:
        provider.bind()
    
    assert excinfo.value.args[0] == "Binding exception"

def test_provider_bind_update_existing_binding():
    """Test that calling bind multiple times updates existing bindings."""
    provider = Provider()

    # Initial binding (Class A -> Class B)
    provider.bind(cls=ClassA, new_cls=ClassB)
    assert provider._bindings[ClassA] == ClassB

    # Update binding (Class A -> ClassA)
    provider.bind(cls=ClassA, new_cls=ClassA)
    assert provider._bindings[ClassA] == ClassA
