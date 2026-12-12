import pytest
from unittest.mock import Mock
from parso import parse, load_grammar

# We use mocker from pytest to patch internal functions
# load_grammar is the critical dependency we need to control
@pytest.fixture(autouse=True)
def mock_load_grammar(mocker):
    # Create a mock grammar object
    mock_grammar = Mock()
    # Ensure the mock grammar has a callable 'parse' method
    mock_grammar.parse = Mock()
    
    # Patch load_grammar to always return our controlled mock_grammar
    mocker.patch('parso.load_grammar', return_value=mock_grammar)
    
    return mock_grammar

def test_parse_basic_execution(mock_load_grammar):
    """Tests successful execution when no arguments are provided."""
    
    # Execute parse
    result = parse()
    
    # 1. Check if load_grammar was called (with default version=None)
    load_grammar.assert_called_once_with(version=None)
    
    # 2. Check if the grammar's parse method was called (with no arguments)
    mock_load_grammar.parse.assert_called_once_with(None, {})
    
    # 3. Check the returned value
    assert result is mock_load_grammar.parse.return_value

def test_parse_with_code(mock_load_grammar):
    """Tests successful parsing when code is provided."""
    code_snippet = "def foo(): pass"
    
    # Execute parse
    parse(code=code_snippet)
    
    # Check if the grammar's parse method was called with the code
    mock_load_grammar.parse.assert_called_once_with(code_snippet, {})

def test_parse_with_custom_kwargs(mock_load_grammar):
    """Tests that all relevant kwargs are passed through to the grammar.parse method."""
    custom_kwargs = {"debug": True, "options": "fast"}
    
    # Execute parse
    parse(**custom_kwargs)
    
    # Check if the grammar's parse method was called with the custom kwargs
    # Note: The 'version' kwarg should NOT be present here, as it is popped first.
    mock_load_grammar.parse.assert_called_once_with(None, custom_kwargs)

def test_parse_with_version_and_code(mock_load_grammar):
    """Tests that 'version' is passed to load_grammar but NOT to grammar.parse."""
    expected_version = "1.2.3"
    code_snippet = "a = 1"
    
    # Execute parse
    parse(code=code_snippet, version=expected_version, debug=True)
    
    # 1. Check if load_grammar was called with the correct version
    load_grammar.assert_called_once_with(version=expected_version)
    
    # 2. Check if the grammar's parse method was called correctly
    # Only code and remaining kwargs (like debug) should be present.
    mock_load_grammar.parse.assert_called_once_with(code_snippet, {"debug": True})

def test_parse_version_extraction(mock_load_grammar):
    """Tests that the version argument is correctly extracted and used."""
    expected_version = "v2"
    
    parse(version=expected_version)
    
    load_grammar.assert_called_once_with(version=expected_version)
    # Ensure grammar.parse is called with an empty kwargs dict, as 'version' was consumed
    mock_load_grammar.parse.assert_called_once_with(None, {})

def test_parse_error_on_load_grammar(mock_load_grammar):
    """Tests that errors during grammar loading are propagated."""
    expected_error = RuntimeError("Failed to load grammar")
    
    # Configure load_grammar to raise an error
    load_grammar.side_effect = expected_error
    
    with pytest.raises(RuntimeError) as excinfo:
        parse()
        
    assert str(expected_error) in str(excinfo.value)

def test_parse_error_on_grammar_parse(mock_load_grammar):
    """Tests that errors during the actual parsing process are propagated."""
    expected_error = SyntaxError("Invalid syntax")
    
    # Configure the mock parse method to raise an error
    mock_load_grammar.parse.side_effect = expected_error
    
    with pytest.raises(SyntaxError) as excinfo:
        parse(code="invalid code")
        
    assert "Invalid syntax" in str(excinfo.value)
