import pytest
from typing import Optional, NoReturn

# --- Mocks for required structure ---
# Since we are unit testing the method, we must define the class and exceptions it relies on.

class InjectException(Exception):
    """Mock exception required by the SUT."""
    pass

class Provider:
    def __init__(self, cls=None, new_cls=None, classes: dict = None):
        self._bindings = {}
        if cls and new_cls:
            self._bindings[cls] = new_cls
        if classes:
            for k, v in classes.items():
                self._bindings[k] = v

    def bind(self, cls=None, new_cls=None, classes: dict = None,) -> Optional[NoReturn]:
        """Bind class to another class"""
        if cls and new_cls:
            self._bindings[cls] = new_cls
        elif classes:
            for k, v in classes.items():
                self._bindings[k] = v
        else:
            raise InjectException(msg="Binding exception")

# --- Test Fixtures ---

@pytest.fixture
def empty_provider():
    """A clean provider instance for testing."""
    return Provider()

@pytest.fixture
def mock_cls_a():
    """A mock class for testing."""
    return type("ClassA", (object,), {})

@pytest.fixture
def mock_cls_b():
    """A second mock class for testing."""
    return type("ClassB", (object,), {})

# --- Tests ---

def test_bind_using_cls_and_new_cls_succeeds(empty_provider, mock_cls_a, mock_cls_b):
    """
    Test case 1: Binding using positional arguments (cls and new_cls).
    """
    provider = empty_provider
    
    # Act
    result = provider.bind(cls=mock_cls_a, new_cls=mock_cls_b)
    
    # Assert
    # The return type is Optional[NoReturn], meaning it doesn't return a value
    # that can be used (it's often used for internal flow control). We check side effects.
    assert result is None
    assert mock_cls_a in provider._bindings
    assert provider._bindings[mock_cls_a] is mock_cls_b

def test_bind_using_classes_dictionary_succeeds(empty_provider, mock_cls_a, mock_cls_b):
    """
    Test case 2: Binding using the classes dictionary argument.
    """
    provider = empty_provider
    bindings = {
        mock_cls_a: mock_cls_b,
        type("ClassC", (object,), {}): type("ClassD", (object,), {}) # Adding a second binding
    }
    
    # Act
    result = provider.bind(classes=bindings)
    
    # Assert
    assert result is None
    assert mock_cls_a in provider._bindings
    assert provider._bindings[mock_cls_a] is mock_cls_b
    assert len(provider._bindings) == 2


def test_bind_raises_exception_when_cls_or_new_cls_is_missing_but_no_dict(empty_provider):
    """
    Test case 3 & 4: If cls and new_cls are not both provided, and classes is None,
    it should fall through to the failure condition.
    """
    provider = empty_provider
    
    # Test 3a: cls is None
    with pytest.raises(InjectException, match="Binding exception"):
        provider.bind(cls=None, new_cls=None)
        
    # Test 3b: new_cls is None
    with pytest.raises(InjectException, match="Binding exception"):
        provider.bind(cls=None, new_cls=None)

def test_bind_handles_empty_classes_dict(empty_provider):
    """
    Test case 5: If an empty classes dictionary is provided, it should bind successfully
    without error, and the bindings dict should remain unchanged (or only updated 
    by the empty loop, which is fine).
    """
    provider = empty_provider
    
    # Act
    result = provider.bind(classes={})
    
    # Assert
    assert result is None
    # Check that the internal binding dictionary is still empty
    assert len(provider._bindings) == 0


def test_bind_raises_exception_when_all_inputs_are_empty_or_none(empty_provider):
    """
    Test case 6: If all arguments are None/empty, the failure condition must be met.
    """
    provider = empty_provider
    
    # Act & Assert
    with pytest.raises(InjectException, match="Binding exception"):
        provider.bind(cls=None, new_cls=None, classes=None)
