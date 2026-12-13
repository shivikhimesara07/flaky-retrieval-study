import pytest
from pythondi import Provider, InjectException

def test_bind_with_class_argument():
    """Test binding a specific class to a new class using cls and new_cls."""
    provider = Provider()
    provider.bind(int, str)
    assert provider._bindings[int] == str

def test_bind_class_overwrite():
    """Test that subsequent class bindings overwrite existing ones."""
    provider = Provider()
    provider.bind(int, str)
    assert provider._bindings[int] == str
    
    # Overwrite
    provider.bind(int, dict)
    assert provider._bindings[int] == dict

def test_bind_with_classes_argument():
    """Test binding multiple items using the classes dictionary."""
    provider = Provider()
    bind_data = {int: str, float: bool}
    provider.bind(classes=bind_data)
    
    assert provider._bindings[int] == str
    assert provider._bindings[float] == bool

def test_bind_dict_overwrite():
    """Test that subsequent dictionary bindings overwrite existing ones."""
    provider = Provider()
    
    # First binding
    provider.bind(classes={int: str})
    assert provider._bindings[int] == str
    
    # Overwrite
    provider.bind(classes={int: dict})
    assert provider._bindings[int] == dict

def test_bind_class_takes_priority_over_dict():
    """Test that the cls/new_cls binding takes precedence if both are provided."""
    provider = Provider()
    
    # The class binding should execute first, ignoring the dict argument
    provider.bind(int, str, classes={int: dict})
    
    assert provider._bindings[int] == str

def test_bind_raises_exception_when_no_arguments():
    """Test that InjectException is raised when no valid binding arguments are provided."""
    provider = Provider()
    
    with pytest.raises(InjectException, match="Binding exception"):
        provider.bind()

def test_bind_raises_exception_when_only_classes_is_none():
    """Test that InjectException is raised if only two arguments are provided, but they are None."""
    provider = Provider()
    
    # cls=None, new_cls=None, classes=None
    with pytest.raises(InjectException, match="Binding exception"):
        provider.bind(None, None, None)
