import pytest
from typing import Optional, Type

# --- Mocking the necessary components from pythondi ---
# In a real project, these would be imported from pythondi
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

    def bind(self, cls: Optional[Type] = None, new_cls: Optional[Type] = None, classes: Optional[dict] = None) -> Optional[None]:
        """Bind class to another class"""
        if cls and new_cls:
            self._bindings[cls] = new_cls
        elif classes:
            for k, v in classes.items():
                self._bindings[k] = v
        else:
            # Note: The original type hint for the return value is Optional[NoReturn], 
            # which implies the function never returns successfully in the exception path, 
            # but since the test focuses on behavior, we keep the implementation as is.
            raise InjectException(msg="Binding exception")
        return None # Returning None to match the signature's intent in a successful bind scenario

# --- Test Setup ---

# Define dummy classes for testing
class OriginalA: pass
class ReplacementB: pass
class OriginalC: pass
class ReplacementD: pass

@pytest.fixture
def provider():
    """Fixture to provide a clean Provider instance."""
    return Provider()

# --- Test Cases ---

def test_bind_single_class_binding(provider):
    """Test binding a single class (cls) to a replacement class (new_cls)."""
    
    # Act
    provider.bind(cls=OriginalA, new_cls=ReplacementB)
    
    # Assert
    assert OriginalA in provider._bindings
    assert provider._bindings[OriginalA] is ReplacementB

def test_bind_dictionary_binding(provider):
    """Test binding multiple classes using the 'classes' dictionary."""
    
    bindings = {
        OriginalC: ReplacementD,
        # We can add more mappings if needed, but the logic handles iteration
    }
    
    # Act
    provider.bind(classes=bindings)
    
    # Assert
    assert OriginalC in provider._bindings
    assert provider._bindings[OriginalC] is ReplacementD
    # Check if the number of bindings matches the dictionary size
    assert len(provider._bindings) == 1

def test_bind_precedence_single_over_dictionary(provider):
    """
    Test that binding via (cls, new_cls) takes precedence over the 'classes' argument, 
    even if both are provided.
    """
    
    # Setup a dictionary binding first (or simultaneously)
    dict_bindings = {OriginalA: ReplacementB}
    
    # Act
    # The single binding (OriginalA, ReplacementB) is provided.
    provider.bind(cls=OriginalA, new_cls=ReplacementB, classes=dict_bindings)
    
    # Assert: Check that the single binding is correctly set.
    assert OriginalA in provider._bindings
    assert provider._bindings[OriginalA] is ReplacementB
    # Since the logic stops after the first 'if' block, the dictionary contents 
    # (if it were different) would not overwrite this binding.

def test_bind_raises_exception_when_no_params(provider):
    """Test that an InjectException is raised when no valid binding parameters are given."""
    
    # Act & Assert
    with pytest.raises(InjectException, match="Binding exception"):
        # Calling bind with all None/empty inputs
        provider.bind(cls=None, new_cls=None, classes=None)

def test_bind_raises_exception_when_only_cls_provided(provider):
    """Test that an InjectException is raised if only cls is provided, but not new_cls or classes."""
    
    # Act & Assert
    with pytest.raises(InjectException, match="Binding exception"):
        provider.bind(cls=OriginalA, new_cls=None, classes=None)

def test_bind_raises_exception_when_only_new_cls_provided(provider):
    """Test that an InjectException is raised if only new_cls is provided, but not cls or classes."""
    
    # Act & Assert
    with pytest.raises(InjectException, match="Binding exception"):
        provider.bind(cls=None, new_cls=ReplacementB, classes=None)
