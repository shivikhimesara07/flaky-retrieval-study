import pytest
from pythondi import Provider, InjectException

@pytest.fixture
def provider():
    """Fixture providing a fresh Provider instance."""
    return Provider()

def test_bind_single_pair(provider):
    """Test binding a single class pair (cls, new_cls)."""
    cls_a = int
    new_cls_a = str
    
    provider.bind(cls_a, new_cls_a)
    
    # Assert the internal state
    assert cls_a in provider._bindings
    assert provider._bindings[cls_a] == new_cls_a

def test_bind_dictionary(provider):
    """Test binding multiple classes using the classes dictionary."""
    bindings = {
        'key1': 'value1',
        'key2': 'value2',
        'key3': 'value3'
    }
    
    provider.bind(classes=bindings)
    
    # Assert all bindings were added correctly
    for k, v in bindings.items():
        assert k in provider._bindings
        assert provider._bindings[k] == v
    
    assert len(provider._bindings) == 3

def test_bind_chaining_bindings(provider):
    """Test that subsequent calls to bind correctly layer the bindings."""
    # 1. Bind single pair
    provider.bind(int, str)
    assert provider._bindings[int] == str
    
    # 2. Bind dictionary
    provider.bind(classes={'float': bool})
    assert provider._bindings['float'] == bool
    
    # 3. Overwrite existing binding
    provider.bind(int, complex)
    assert provider._bindings[int] == complex
    
    assert len(provider._bindings) == 2 # int and float

def test_bind_raises_exception_when_no_arguments(provider):
    """Test that bind raises InjectException if no valid arguments are provided."""
    with pytest.raises(InjectException, match="Binding exception"):
        provider.bind()

def test_bind_raises_exception_when_only_cls_or_new_cls(provider):
    """Test that bind raises InjectException if only one argument (cls or new_cls) is provided."""
    
    # Only cls
    with pytest.raises(InjectException, match="Binding exception"):
        provider.bind(int)

    # Only new_cls
    with pytest.raises(InjectException, match="Binding exception"):
        provider.bind(str)
        
def test_bind_dictionary_and_pair_simultaneously_only_pair_wins(provider):
    """
    Test that if both (cls, new_cls) and classes are provided, 
    the (cls, new_cls) pair takes precedence based on the implementation logic.
    
    Note: The implementation logic is:
    if cls and new_cls: # This block runs first and satisfies the condition
        ...
    elif classes: # This block is skipped
        ...
    """
    cls_a = int
    new_cls_a = str
    
    classes = {'float': bool}
    
    # Pass both
    provider.bind(cls_a, new_cls_a, classes=classes)
    
    # Assert the pair was set
    assert provider._bindings[cls_a] == new_cls_a
    
    # Assert the dictionary binding was NOT set (because the 'if cls and new_cls' branch was taken)
    assert 'float' not in provider._bindings
