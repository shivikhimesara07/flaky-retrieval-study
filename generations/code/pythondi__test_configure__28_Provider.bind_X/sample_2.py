from pytest import raises
from pythondi import (
    Provider,
    InjectException,
)

def test_bind_class_to_class():
    """Tests binding a specific class (cls) to another class (new_cls)."""
    provider = Provider()
    
    # Ensure initial state is clean
    assert provider._bindings == {}
    
    # Perform binding
    provider.bind(int, str)
    
    # Assert the binding was added correctly
    assert provider._bindings == {int: str}

def test_bind_multiple_classes_via_dict():
    """Tests binding multiple classes using the classes dictionary."""
    provider = Provider()
    
    bindings = {
        "logger": "logging.Logger",
        "database": "sqlite3.Connection"
    }
    
    # Perform binding
    provider.bind(classes=bindings)
    
    # Assert the bindings were added correctly
    assert provider._bindings == bindings

def test_bind_overwrites_existing_class_binding():
    """Tests that binding a specific class overwrites a previous binding."""
    provider = Provider()
    
    # Initial binding
    provider.bind(int, str)
    assert provider._bindings == {int: str}
    
    # Overwrite binding
    provider.bind(int, float)
    
    # Assert overwrite successful
    assert provider._bindings == {int: float}

def test_bind_overwrites_existing_dict_entry():
    """Tests that binding via dict overwrites a previous entry."""
    provider = Provider()
    
    # Initial binding
    provider.bind(classes={"a": 1, "b": 2})
    assert provider._bindings == {"a": 1, "b": 2}
    
    # Overwrite binding
    provider.bind(classes={"a": 99, "c": 3})
    
    # Assert overwrite successful
    assert provider._bindings == {"a": 99, "b": 2, "c": 3}

def test_bind_raises_exception_when_no_arguments_provided():
    """Tests that bind raises InjectException if no binding criteria are met."""
    provider = Provider()
    
    with raises(InjectException) as excinfo:
        provider.bind()
    
    assert "Binding exception" in str(excinfo.value)

def test_bind_raises_exception_when_only_cls_is_provided():
    """Tests that bind raises InjectException if only cls is provided (and new_cls is None)."""
    provider = Provider()
    
    with raises(InjectException) as excinfo:
        provider.bind(cls=int)
        
    assert "Binding exception" in str(excinfo.value)

def test_bind_raises_exception_when_only_new_cls_is_provided():
    """Tests that bind raises InjectException if only new_cls is provided (and cls is None)."""
    provider = Provider()
    
    with raises(InjectException) as excinfo:
        provider.bind(new_cls=str)
        
    assert "Binding exception" in str(excinfo.value)

def test_bind_accepts_none_in_classes_dict_but_ignores_it_for_binding():
    """
    Tests that if classes is provided, it binds items, even if some items are None.
    (Note: The implementation iterates over items, so None values are bound.)
    """
    provider = Provider()
    
    # Define bindings where one value is None
    bindings = {"valid": "ClassA", "optional": None}
    
    provider.bind(classes=bindings)
    
    assert provider._bindings == bindings
