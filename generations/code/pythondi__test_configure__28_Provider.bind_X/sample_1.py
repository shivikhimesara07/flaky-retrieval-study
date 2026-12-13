import pytest
from pythondi import Provider, InjectException

def test_bind_single_class_binding():
    """Test binding a specific class to another specific class."""
    provider = Provider()
    
    class Old: pass
    class New: pass
    
    provider.bind(Old, New)
    
    assert provider._bindings[Old] == New

def test_bind_dict_binding():
    """Test binding multiple classes using a dictionary."""
    provider = Provider()
    
    class A: pass
    class B: pass
    class C: pass
    
    bindings = {A: B, C: B}
    provider.bind(classes=bindings)
    
    assert provider._bindings[A] == B
    assert provider._bindings[C] == B
    assert len(provider._bindings) == 2

def test_bind_overrides_existing_binding_class():
    """Test that binding using cls/new_cls overrides a previous dictionary binding."""
    provider = Provider()
    
    class OldA: pass
    class NewB: pass
    
    # Initial dictionary binding
    provider.bind(classes={OldA: object()})
    assert provider._bindings[OldA] == object()
    
    # Override using cls/new_cls
    provider.bind(OldA, NewB)
    
    assert provider._bindings[OldA] == NewB

def test_bind_overrides_existing_binding_dict():
    """Test that binding using dict overrides a previous binding."""
    provider = Provider()
    
    class OldA: pass
    class NewB: pass
    
    # Initial class binding
    provider.bind(OldA, object())
    assert provider._bindings[OldA] == object()
    
    # Override using dictionary
    provider.bind(classes={OldA: NewB})
    
    assert provider._bindings[OldA] == NewB

def test_bind_no_arguments_raises_exception():
    """Test that calling bind with no arguments raises InjectException."""
    provider = Provider()
    
    with pytest.raises(InjectException) as excinfo:
        provider.bind()
    assert "Binding exception" in str(excinfo.value)

def test_bind_empty_dict_raises_exception():
    """Test that calling bind with an empty dictionary raises InjectException."""
    provider = Provider()
    
    # The logic flow requires either (cls and new_cls) OR (classes is not None and classes is not empty)
    # An empty dict satisfies the `elif classes:` check if we assume classes is truthy, but since it's empty, 
    # the loop won't run, and if the check was purely based on the input type, it might pass. 
    # However, based on the provided implementation:
    # if cls and new_cls: ...
    # elif classes: # Empty dict is falsy, so this branch is skipped if cls/new_cls are None
    # else: raise InjectException
    
    with pytest.raises(InjectException) as excinfo:
        provider.bind(classes={})
    assert "Binding exception" in str(excinfo.value)
