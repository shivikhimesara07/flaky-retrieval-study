import typing
from pytest import raises
from pythondi import Provider, InjectException


def test_bind_basic_class_binding():
    """Test binding using cls and new_cls."""
    provider = Provider()
    provider.bind(cls=int, new_cls=str)
    # Note: access to _bindings is used here to test internal state change, 
    # which is acceptable in a unit test for a specific method.
    assert provider._bindings[int] == str


def test_bind_basic_dict_binding():
    """Test binding using the classes dictionary argument."""
    provider = Provider()
    binding_dict = {int: str}
    provider.bind(classes=binding_dict)
    assert provider._bindings[int] == str


def test_bind_overwrite_class_binding():
    """Test that binding via cls/new_cls overwrites existing bindings."""
    provider = Provider()
    # Initial binding
    provider.bind(cls=int, new_cls=bool)
    assert provider._bindings[int] == bool

    # Overwrite binding
    provider.bind(cls=int, new_cls=float)
    assert provider._bindings[int] == float


def test_bind_overwrite_dict_binding():
    """Test that binding via classes dictionary overwrites existing bindings."""
    provider = Provider()
    # Initial binding
    provider.bind(classes={int: bool})
    assert provider._bindings[int] == bool

    # Overwrite binding
    new_binding_dict = {int: float}
    provider.bind(classes=new_binding_dict)
    assert provider._bindings[int] == float


def test_bind_mixed_overwriting_scenario_class_then_dict():
    """Test that a dictionary binding overwrites a prior class binding."""
    provider = Provider()
    
    # 1. Bind A -> B (via class arguments)
    provider.bind(cls=int, new_cls=str)
    assert provider._bindings[int] == str

    # 2. Overwrite A -> C (via dictionary arguments)
    new_binding_dict = {int: float}
    provider.bind(classes=new_binding_dict)
    assert provider._bindings[int] == float


def test_bind_mixed_overwriting_scenario_dict_then_class():
    """Test that a class binding overwrites a prior dictionary binding."""
    provider = Provider()

    # 1. Bind A -> B (via dictionary arguments)
    initial_binding_dict = {int: str}
    provider.bind(classes=initial_binding_dict)
    assert provider._bindings[int] == str

    # 2. Overwrite A -> C (via class arguments)
    provider.bind(cls=int, new_cls=float)
    assert provider._bindings[int] == float


def test_bind_multiple_bindings_via_dict():
    """Test binding multiple items using a single dictionary call."""
    provider = Provider()
    binding_dict = {int: str, bool: float}
    provider.bind(classes=binding_dict)
    assert provider._bindings[int] == str
    assert provider._bindings[bool] == float


# --- Error Handling Tests ---

def test_bind_raises_exception_when_no_arguments_are_provided():
    """Test that binding fails if no parameters (cls, new_cls, classes) are provided."""
    provider = Provider()
    with raises(InjectException, match="Binding exception"):
        provider.bind()


def test_bind_raises_exception_when_only_cls_is_provided():
    """Test that binding fails if only cls is provided (missing new_cls or classes)."""
    provider = Provider()
    # This call matches: cls=int, new_cls=None, classes=None
    with raises(InjectException, match="Binding exception"):
        provider.bind(cls=int)


def test_bind_raises_exception_when_only_new_cls_is_provided():
    """Test that binding fails if only new_cls is provided (missing cls or classes)."""
    provider = Provider()
    # This call matches: cls=None, new_cls=str, classes=None
    with raises(InjectException, match="Binding exception"):
        provider.bind(new_cls=str)
