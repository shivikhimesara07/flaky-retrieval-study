import pytest
from pythondi import Provider, InjectException

def test_bind_single_class_pair_success():
    """Test binding a single class pair using cls and new_cls."""
    provider = Provider()
    
    # Use standard types as placeholders for classes
    cls_to_bind = int
    new_cls = str
    
    provider.bind(cls=cls_to_bind, new_cls=new_cls)
    
    assert cls_to_bind in provider._bindings
    assert provider._bindings[cls_to_bind] == new_cls

def test_bind_classes_dict_success():
    """Test binding multiple entries using the classes dictionary."""
    provider = Provider()
    
    bindings_data = {
        int: str,
        float: bool
    }
    
    provider.bind(classes=bindings_data)
    
    assert int in provider._bindings
    assert provider._bindings[int] == str
    
    assert float in provider._bindings
    assert provider._bindings[float] == bool

def test_bind_overwrites_existing_binding_via_class_pair():
    """Test that a subsequent call with cls/new_cls overwrites previous bindings."""
    provider = Provider()
    
    # Initial binding
    provider.bind(classes={int: str})
    assert provider._bindings[int] == str
    
    # Overwrite binding
    provider.bind(cls=int, new_cls=dict)
    
    assert provider._bindings[int] == dict

def test_bind_overwrites_existing_binding_via_classes_dict():
    """Test that a subsequent call with classes overwrites previous bindings."""
    provider = Provider()
    
    # Initial binding
    provider.bind(cls=int, new_cls=str)
    assert provider._bindings[int] == str
    
    # Overwrite binding
    new_bindings = {int: float}
    provider.bind(classes=new_bindings)
    
    assert provider._bindings[int] == float

def test_bind_prefers_class_pair_over_classes_dict():
    """Test that if both cls/new_cls and classes are provided, cls/new_cls takes precedence."""
    provider = Provider()
    
    # The dict suggests int -> bool
    classes_data = {int: bool}
    
    # But we explicitly set int -> str
    provider.bind(cls=int, new_cls=str, classes=classes_data)
    
    assert provider._bindings[int] == str

def test_bind_raises_exception_when_no_arguments_provided():
    """Test that calling bind without any parameters raises InjectException."""
    provider = Provider()
    
    with pytest.raises(InjectException, match="Binding exception"):
        provider.bind()

def test_bind_raises_exception_when_only_cls_is_provided():
    """Test that providing only cls but no new_cls or classes raises InjectException."""
    provider = Provider()
    
    # The implementation requires cls and new_cls for the first branch.
    # If only cls is given, the elif classes: check fails, leading to the final raise.
    with pytest.raises(InjectException, match="Binding exception"):
        provider.bind(cls=int)

def test_bind_raises_exception_when_only_new_cls_is_provided():
    """Test that providing only new_cls but no cls or classes raises InjectException."""
    provider = Provider()
    
    # Same logic as above.
    with pytest.raises(InjectException, match="Binding exception"):
        provider.bind(new_cls=str)
