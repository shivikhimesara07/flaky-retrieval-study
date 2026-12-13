from pytest import raises
from pythondi import Provider, InjectException
from typing import Dict

# Since we are testing the internal state of a private member (_bindings),
# we must ensure the Provider instance is created and used correctly.

def test_bind_class_to_class_success():
    """Test binding a single class to another class."""
    provider = Provider()
    
    # Define mock classes for testing
    class MockCls: pass
    class MockNewCls: pass

    provider.bind(cls=MockCls, new_cls=MockNewCls)
    
    # Check if the binding was added correctly
    assert provider._bindings[MockCls] == MockNewCls

def test_bind_dictionary_success():
    """Test binding multiple items using the 'classes' dictionary."""
    provider = Provider()
    
    bindings: Dict = {
        "key_a": 123,
        "key_b": "value",
        42: None # Test non-string keys
    }

    provider.bind(classes=bindings)

    # Check all bindings were added
    assert provider._bindings["key_a"] == 123
    assert provider._bindings["key_b"] == "value"
    assert provider._bindings[42] is None
    assert len(provider._bindings) == 3

def test_bind_class_binding_precedence_over_dict():
    """
    Test that class binding takes precedence over dictionary binding 
    if both cls/new_cls and classes are provided.
    """
    provider = Provider()
    
    class MockCls: pass
    class MockNewCls: pass
    
    # The method structure is:
    # if cls and new_cls: -> runs this block
    # elif classes: -> skips this block
    # The dictionary binding should NOT occur.
    
    provider.bind(cls=MockCls, new_cls=MockNewCls, classes={'a': 1})
    
    # Check the class binding worked
    assert provider._bindings[MockCls] == MockNewCls
    
    # Check the dict binding was ignored
    assert 'a' not in provider._bindings

def test_bind_raises_exception_if_no_binding_arg_provided():
    """Test that an InjectException is raised if neither cls/new_cls nor classes is provided."""
    provider = Provider()

    # Case 1: Only cls is provided
    with raises(InjectException):
        provider.bind(cls=int)

    # Case 2: Only new_cls is provided
    with raises(InjectException):
        provider.bind(new_cls=str)

    # Case 3: All arguments are None
    with raises(InjectException):
        provider.bind()
