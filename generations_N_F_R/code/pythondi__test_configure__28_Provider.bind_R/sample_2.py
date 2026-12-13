from pytest import raises
from pythondi import Provider, InjectException

def test_bind_class_binding_success():
    """Test binding using cls and new_cls arguments."""
    provider = Provider()
    
    # Using placeholder types for demonstration
    class Original: pass
    class Replacement: pass
    
    provider.bind(cls=Original, new_cls=Replacement)
    
    assert provider._bindings[Original] == Replacement

def test_bind_dict_binding_success():
    """Test binding using the classes dictionary argument."""
    provider = Provider()
    
    class Original: pass
    class Replacement: pass
    
    # The dict itself acts as the classes argument
    class_map = {Original: Replacement}
    
    provider.bind(classes=class_map)
    
    assert provider._bindings[Original] == Replacement

def test_bind_class_overwrites_dict_binding():
    """Test that explicit class binding takes priority over existing dictionary bindings."""
    provider = Provider()
    
    class Original: pass
    class DictReplacement: pass
    class NewReplacement: pass
    
    # 1. Set initial binding via dict
    provider.bind(classes={Original: DictReplacement})
    assert provider._bindings[Original] == DictReplacement
    
    # 2. Override using cls/new_cls
    provider.bind(cls=Original, new_cls=NewReplacement)
    
    assert provider._bindings[Original] == NewReplacement

def test_bind_dict_updates_existing_binding():
    """Test that binding via classes updates existing keys."""
    provider = Provider()
    
    class Original: pass
    class InitialReplacement: pass
    class NewReplacement: pass
    
    # 1. Set initial binding via dict
    provider.bind(classes={Original: InitialReplacement})
    assert provider._bindings[Original] == InitialReplacement
    
    # 2. Update using classes dictionary
    new_map = {Original: NewReplacement}
    provider.bind(classes=new_map)
    
    assert provider._bindings[Original] == NewReplacement

def test_bind_raises_exception_when_no_args_provided():
    """Test that an InjectException is raised if no valid binding arguments are given."""
    provider = Provider()
    
    with raises(InjectException) as excinfo:
        # Calling bind with no arguments
        provider.bind()
    
    assert "Binding exception" in str(excinfo.value)

def test_bind_raises_exception_when_only_cls_provided():
    """Test that an InjectException is raised if only cls is provided but new_cls is missing."""
    provider = Provider()
    
    class Original: pass
    
    # Binding requires both cls and new_cls, or classes dict.
    with raises(InjectException) as excinfo:
        provider.bind(cls=Original)
    
    assert "Binding exception" in str(excinfo.value)

def test_bind_raises_exception_when_only_new_cls_provided():
    """Test that an InjectException is raised if only new_cls is provided."""
    provider = Provider()
    
    class Replacement: pass
    
    with raises(InjectException) as excinfo:
        provider.bind(new_cls=Replacement)
    
    assert "Binding exception" in str(excinfo.value)
