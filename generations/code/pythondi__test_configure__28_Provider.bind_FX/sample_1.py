from pytest import raises
from pythondi import Provider, InjectException
from typing import Type

def test_bind_single_cls_and_new_cls():
    """Tests binding a single class using cls and new_cls arguments."""
    provider = Provider()
    
    class OldClass: pass
    class NewClass: pass

    provider.bind(OldClass, NewClass)
    
    assert provider._bindings[OldClass] == NewClass

def test_bind_classes_dict():
    """Tests binding multiple classes using the classes dictionary argument."""
    provider = Provider()
    
    class A: pass
    class B: pass
    class C: pass
    
    bindings = {
        A: B,
        C: C # Self-binding
    }
    
    provider.bind(classes=bindings)
    
    assert provider._bindings[A] == B
    assert provider._bindings[C] == C
    assert len(provider._bindings) == 2

def test_bind_overwrite_existing_binding():
    """Tests that a subsequent bind operation correctly overwrites an existing binding."""
    provider = Provider()
    
    class OldClass: pass
    class NewClass: pass
    class ReplacementClass: pass

    # Initial binding
    provider.bind(OldClass, NewClass)
    assert provider._bindings[OldClass] == NewClass
    
    # Overwrite binding
    provider.bind(OldClass, ReplacementClass)
    assert provider._bindings[OldClass] == ReplacementClass
    assert len(provider._bindings) == 1

def test_bind_mixed_operations():
    """Tests sequential binding using both single class and dictionary methods."""
    provider = Provider()
    
    class A: pass
    class B: pass
    class C: pass
    class D: pass

    # Bind A -> B
    provider.bind(A, B)
    assert provider._bindings[A] == B
    
    # Bind C -> D
    provider.bind(classes={C: D})
    assert provider._bindings[C] == D

    # Overwrite A -> B with A -> C
    provider.bind(A, C)
    assert provider._bindings[A] == C
    
    assert len(provider._bindings) == 2
    
def test_bind_raises_exception_when_no_valid_args():
    """Tests that InjectException is raised if no valid binding arguments are provided."""
    provider = Provider()
    
    # Case 1: All None
    with raises(InjectException) as excinfo:
        provider.bind(None, None, None)
    assert "Binding exception" in str(excinfo.value)

    # Case 2: Only cls (without new_cls)
    with raises(InjectException) as excinfo:
        provider.bind(object)
    assert "Binding exception" in str(excinfo.value)

    # Case 3: Only new_cls (without cls)
    with raises(InjectException) as excinfo:
        provider.bind(None, object)
    assert "Binding exception" in str(excinfo.value)
