from pytest import raises
from typing import Optional

# Assuming these classes are available in the scope for testing
# We define dummy versions here for self-contained testing, 
# but in a real project, they would be imported.
class InjectException(Exception):
    pass

class Provider:
    def __init__(self, cls=None, new_cls=None, classes: dict = None):
        self._bindings = {}
    
        if cls and new_cls:
            self._bindings[cls] = new_cls
    
        if classes:
            for k, v in classes.items():
                self._bindings[k] = v

    def bind(self, cls=None, new_cls=None, classes: dict = None,) -> Optional[None]:
        """Bind class to another class"""
        if cls and new_cls:
            self._bindings[cls] = new_cls
        elif classes:
            for k, v in classes.items():
                self._bindings[k] = v
        else:
            raise InjectException(msg="Binding exception")


def test_provider_bind_single_class_binding():
    """Tests binding a single class using cls and new_cls."""
    provider = Provider()
    
    class Original: pass
    class Replacement: pass
    
    provider.bind(Original, Replacement)
    
    assert provider._bindings[Original] == Replacement

def test_provider_bind_dictionary_binding():
    """Tests binding multiple classes using the 'classes' dictionary."""
    provider = Provider()
    
    class A: pass
    class B: pass
    class C: pass
    
    bindings = {A: B, C: B}
    provider.bind(classes=bindings)
    
    assert provider._bindings[A] == B
    assert provider._bindings[C] == B
    assert len(provider._bindings) == 2

def test_provider_bind_overwriting_existing_binding():
    """Tests that a subsequent bind call overwrites previous bindings."""
    provider = Provider()
    
    class Original1: pass
    class Replacement1: pass
    class Original2: pass
    class Replacement2: pass
    
    # Initial binding
    provider.bind(Original1, Replacement1)
    assert provider._bindings[Original1] == Replacement1
    
    # Overwrite binding using dictionary
    provider.bind(classes={Original1: Replacement2})
    assert provider._bindings[Original1] == Replacement2
    
    # Add new binding
    provider.bind(Original2, Replacement2)
    assert provider._bindings[Original2] == Replacement2
    assert len(provider._bindings) == 2

def test_provider_bind_mixed_bindings():
    """Tests combining single class binding and dictionary binding."""
    provider = Provider()
    
    class A: pass
    class B: pass
    class C: pass
    class D: pass
    
    # 1. Single class binding
    provider.bind(A, B)
    assert provider._bindings[A] == B
    
    # 2. Dictionary binding (adding C and overwriting A)
    mixed_bindings = {A: D, C: B}
    provider.bind(classes=mixed_bindings)
    
    assert provider._bindings[A] == D  # Overwritten
    assert provider._bindings[C] == B  # New addition
    assert len(provider._bindings) == 2

def test_provider_bind_raises_exception_when_no_args_provided():
    """Tests that InjectException is raised when bind is called without valid arguments."""
    provider = Provider()
    
    # Case 1: No arguments
    with raises(InjectException) as excinfo:
        provider.bind()
    assert "Binding exception" in str(excinfo.value)

    # Case 2: Only one argument (e.g., only cls, but no new_cls or classes)
    class TestClass: pass
    with raises(InjectException) as excinfo:
        provider.bind(cls=TestClass)
    assert "Binding exception" in str(excinfo.value)
    
    # Case 3: Only one argument (e.g., only classes dict, but it is empty)
    provider_empty = Provider()
    with raises(InjectException) as excinfo:
        provider_empty.bind(classes={}) # Note: The implementation treats {} as 'classes' is provided, but since the loop runs and does nothing, it technically doesn't raise here unless we check for empty dict explicitly.
                                        # However, based on the implementation logic (`elif classes:`), an empty dict passes the check. 
                                        # If the requirement is that classes must be non-empty, the function would need modification. 
                                        # Sticking strictly to the provided implementation, we test the explicit failure cases.
    
    # Re-testing failure case: None, None, None
    with raises(InjectException):
        provider.bind(None, None, None)
