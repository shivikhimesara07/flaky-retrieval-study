from pytest import raises
from pythondi import Provider, InjectException
from typing import Dict

def test_bind_class_successful_binding():
    """Tests binding using cls and new_cls arguments."""
    provider = Provider()
    cls_key = 100
    new_cls_value = "NewClass"
    
    provider.bind(cls=cls_key, new_cls=new_cls_value)
    
    # Assert the binding occurred
    assert provider.bindings[cls_key] == new_cls_value

def test_bind_classes_successful_binding():
    """Tests binding using the classes dictionary argument."""
    provider = Provider()
    binding_dict: Dict[int, str] = {1: "A", 2: "B"}
    
    provider.bind(classes=binding_dict)
    
    # Assert all bindings from the dictionary are present
    assert provider.bindings[1] == "A"
    assert provider.bindings[2] == "B"
    assert len(provider.bindings) == 2

def test_bind_overwriting_existing_binding():
    """Tests that a subsequent bind call overwrites an existing binding."""
    provider = Provider()
    
    # Initial binding
    provider.bind(classes={1: "OldClass"})
    assert provider.bindings[1] == "OldClass"
    
    # Overwrite using class/new_cls
    provider.bind(cls=1, new_cls="NewClass")
    assert provider.bindings[1] == "NewClass"
    
    # Overwrite using classes dict
    provider.bind(classes={1: "NewestClass"})
    assert provider.bindings[1] == "NewestClass"

def test_bind_sequential_mixed_binding():
    """Tests binding sequentially using both methods."""
    provider = Provider()
    
    # 1. Initial binding (Dict)
    provider.bind(classes={10: "A"})
    assert provider.bindings[10] == "A"
    
    # 2. Second binding (cls/new_cls)
    provider.bind(cls=20, new_cls="B")
    assert provider.bindings[20] == "B"
    
    # Check size
    assert len(provider.bindings) == 2

def test_bind_raises_exception_when_no_bindings_are_provided():
    """Tests that bind raises InjectException when no valid input is given."""
    provider = Provider()
    
    # Case 1: No arguments
    with raises(InjectException) as excinfo:
        provider.bind()
    assert "Binding exception" in str(excinfo.value)

    # Case 2: Only None inputs
    with raises(InjectException) as excinfo:
        provider.bind(cls=None, new_cls=None, classes=None)
    assert "Binding exception" in str(excinfo.value)

def test_bind_raises_exception_when_only_cls_is_provided():
    """Tests that bind fails if only cls is provided but new_cls is missing."""
    provider = Provider()
    
    # The implementation requires both cls and new_cls to be truthy
    with raises(InjectException) as excinfo:
        provider.bind(cls=1)
    assert "Binding exception" in str(excinfo.value)

def test_bind_raises_exception_when_only_new_cls_is_provided():
    """Tests that bind fails if only new_cls is provided but cls is missing."""
    provider = Provider()
    
    # The implementation requires both cls and new_cls to be truthy
    with raises(InjectException) as excinfo:
        provider.bind(new_cls="SomeClass")
    assert "Binding exception" in str(excinfo.value)
