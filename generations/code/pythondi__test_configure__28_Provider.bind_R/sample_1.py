from pytest import raises
from pythondi import Provider, InjectException

def test_bind_class_binding_sets_value():
    """Test that bind correctly sets a single class binding (cls, new_cls)."""
    provider = Provider()
    provider.bind(cls=int, new_cls=str)
    assert provider.bindings[int] == str

def test_bind_classes_dict_binding_sets_values():
    """Test that bind correctly sets multiple bindings via the classes dictionary."""
    provider = Provider()
    bindings = {int: str, float: bool}
    provider.bind(classes=bindings)
    assert provider.bindings[int] == str
    assert provider.bindings[float] == bool

def test_bind_class_binding_overrides_existing_binding():
    """Test that a class binding can override a previous binding."""
    provider = Provider()
    # Initial binding
    provider.bind(int, object)
    assert provider.bindings[int] == object

    # Override binding
    provider.bind(int, dict)
    assert provider.bindings[int] == dict

def test_bind_classes_dict_binding_overrides_existing_bindings():
    """Test that a dictionary binding can override previous bindings."""
    provider = Provider()
    # Initial binding
    provider.bind(classes={int: str})
    assert provider.bindings[int] == str

    # Override binding
    new_bindings = {int: float, str: list}
    provider.bind(classes=new_bindings)
    assert provider.bindings[int] == float
    assert provider.bindings[str] == list

def test_bind_prefers_class_binding_over_classes_dict():
    """Test that if both cls/new_cls and classes are provided, the class binding takes precedence."""
    provider = Provider()
    
    # We pass both, but the internal logic should execute the 'if cls and new_cls' block first.
    provider.bind(cls=int, new_cls=dict, classes={int: str})
    
    # Check that the class binding (dict) was used, not the dictionary binding (str)
    assert provider.bindings[int] == dict

def test_bind_raises_exception_when_no_arguments_are_provided():
    """Test that bind raises InjectException if no parameters are given."""
    provider = Provider()
    with raises(InjectException):
        # Passing None for all arguments
        provider.bind(cls=None, new_cls=None, classes=None)
