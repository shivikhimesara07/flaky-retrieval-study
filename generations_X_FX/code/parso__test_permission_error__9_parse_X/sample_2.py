import pytest
from unittest.mock import MagicMock, patch
from parso import parse
from parso import load_grammar

# Helper fixture/mock setup
@pytest.fixture
def mock_grammar():
    """A mock object simulating a parso.Grammar instance."""
    mock = MagicMock()
    # Configure the mock to return a predictable result when 'parse' is called
    mock.parse.return_value = "MockParsedOutput"
    return mock

@patch('parso.load_grammar')
def test_parse_success_with_code(mock_load_grammar, mock_grammar):
    """
    Tests successful parsing when code is provided.
    """
    # Set up the mock behavior: load_grammar returns our mock grammar
    mock_load_grammar.return_value = mock_grammar

    code_to_parse = "def foo(): pass"
    
    # Call the function under test
    result = parse(code=code_to_parse)

    # Assertions
    
    # 1. Check that load_grammar was called (with default version None)
    mock_load_grammar.assert_called_once_with(version=None)
    
    # 2. Check that grammar.parse was called correctly
    mock_grammar.parse.assert_called_once_with(code_to_parse)
    
    # 3. Check the result
    assert result == "MockParsedOutput"

@patch('parso.load_grammar')
def test_parse_success_with_kwargs(mock_load_grammar, mock_grammar):
    """
    Tests that all non-version keyword arguments are passed through to the grammar.parse method.
    """
    mock_load_grammar.return_value = mock_grammar
    
    kwargs = {"path": "test.py", "cache": True, "diff_cache": False}
    code_to_parse = None

    # Call the function under test
    result = parse(code=code_to_parse, **kwargs)

    # Assertions
    
    # 1. Check that load_grammar was called correctly (no kwargs here)
    mock_load_grammar.assert_called_once_with(version=None)

    # 2. Check that grammar.parse received all original kwargs
    mock_grammar.parse.assert_called_once_with(code_to_parse, **kwargs)
    
    # 3. Check the result
    assert result == "MockParsedOutput"

@patch('parso.load_grammar')
def test_parse_handles_version_argument(mock_load_grammar, mock_grammar):
    """
    Tests that the 'version' argument is used to load the grammar and is NOT passed 
    to grammar.parse.
    """
    mock_load_grammar.return_value = mock_grammar
    
    target_version = "v1.2.3"
    code_to_parse = "test"

    # Call the function under test, explicitly passing 'version'
    result = parse(code=code_to_parse, version=target_version)

    # Assertions
    
    # 1. Check that load_grammar was called with the specified version
    mock_load_grammar.assert_called_once_with(version=target_version)
    
    # 2. Check that grammar.parse was called WITHOUT the version argument
    mock_grammar.parse.assert_called_once_with(code_to_parse)
    
    # 3. Check the result
    assert result == "MockParsedOutput"

@patch('parso.load_grammar')
def test_parse_propagates_parse_errors(mock_load_grammar, mock_grammar):
    """
    Tests that if the underlying grammar.parse method raises an exception, 
    it is correctly propagated by the parse utility.
    """
    mock_load_grammar.return_value = mock_grammar
    
    parse_exception = ValueError("Syntax Error in Code")
    mock_grammar.parse.side_effect = parse_exception

    with pytest.raises(ValueError) as excinfo:
        parse(code="invalid code")
    
    assert "Syntax Error in Code" in str(excinfo.value)

@patch('parso.load_grammar')
def test_parse_handles_load_grammar_failure(mock_load_grammar):
    """
    Tests that if load_grammar fails (e.g., file not found, dependency error), 
    the exception is propagated.
    """
    load_exception = RuntimeError("Failed to load grammar definition")
    mock_load_grammar.side_effect = load_exception

    with pytest.raises(RuntimeError) as excinfo:
        parse(code="test code")
    
    assert "Failed to load grammar definition" in str(excinfo.value)
