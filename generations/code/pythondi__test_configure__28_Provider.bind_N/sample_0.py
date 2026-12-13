import pytest
from typing import Dict, Any
from unittest.mock import MagicMock

# --- Mocking the necessary environment ---
# Since we are testing pythondi, we need to mock the dependency InjectException
class InjectException(Exception):
    """Mock exception for testing."""
    pass

# --- The class under test (copied for local testing context) ---
class Provider:
    def __init__(self, cls=None, new_cls=None, classes: dict = None):
        self._bindings = {}
    
        if cls and new_cls:
            self._bindings[cls] = new_cls
    
        if classes:
            for k, v in classes.items():
                self._bindings[k] = v

    def bind(self, cls=None, new_cls=None, classes: dict = None,) -> None:
        """Bind class to another class"""
        if cls and new_cls:
            self._bindings[cls] = new_cls
        elif classes:
            for k, v in classes.items():
                self._bindings[k] = v
        else:
            raise InjectException(msg="Binding exception")

# --- Test Fixtures ---

# Simple mock classes for use in tests
class ClassA: pass
class ClassB: pass
class ClassC: pass

@pytest.fixture
def empty_provider():
    """Provides a fresh Provider instance."""
    return Provider()

# --- Unit Tests ---

def test_bind_using_cls_and_new_cls_success(empty_provider):
    """
    Test successful binding using the positional arguments (cls and new_cls).
    """
    cls_to_bind = ClassA
    new_cls_target = ClassB

    empty_provider.bind(cls=cls_to_bind, new_cls=new_cls_target)

    assert empty_provider._bindings.get(cls_to_bind) is new_cls_target
    assert len(empty_provider._bindings) == 1

def test_bind_using_classes_dict_success(empty_provider):
    """
    Test successful binding using the classes dictionary.
    """
    binding_map: Dict[Any, Any] = {
        ClassC: ClassA,
        ClassB: ClassC,
    }

    empty_provider.bind(classes=binding_map)

    assert empty_provider._bindings.get(ClassC) is ClassA
    assert empty_provider._bindings.get(ClassB) is ClassC
    assert len(empty_provider._bindings) == 2

def test_bind_precedence_cls_over_classes(empty_provider):
    """
    Test that if cls and new_cls are provided, the classes dictionary is ignored.
    """
    # Setup a dict that would normally be used
    binding_map = {ClassA: ClassB}

    # Bind using cls/new_cls, providing the dict as well
    empty_provider.bind(cls=ClassA, new_cls=ClassC, classes=binding_map)

    # Check that only the cls/new_cls binding was made
    assert empty_provider._bindings.get(ClassA) is ClassC
    assert len(empty_provider._bindings) == 1

def test_bind_raises_exception_when_no_bindings_provided(empty_provider):
    """
    Test that an InjectException is raised when neither cls/new_cls nor classes is provided.
    """
    with pytest.raises(InjectException, match="Binding exception"):
        # Calling bind with all arguments being None
        empty_provider.bind(cls=None, new_cls=None, classes=None)

def test_bind_with_empty_classes_dict_raises_exception(empty_provider):
    """
    Test that an InjectException is raised if classes is an empty dictionary,
    and no cls/new_cls were provided.
    """
    # The check 'if classes:' evaluates to False if classes is {}
    with pytest.raises(InjectException, match="Binding exception"):
        empty_provider.bind(classes={})

def test_bind_updates_existing_bindings(empty_provider):
    """
    Test that bind updates existing bindings correctly.
    """
    # 1. Initial binding
    empty_provider.bind(cls=ClassA, new_cls=ClassB)
    assert empty_provider._bindings[ClassA] is ClassB

    # 2. Rebinding the same class
    empty_provider.bind(cls=ClassA, new_cls=ClassC)

    # Check the update
    assert empty_provider._bindings[ClassA] is ClassC
    # Ensure no other unintended bindings were added
    assert len(empty_provider._bindings) == 1
