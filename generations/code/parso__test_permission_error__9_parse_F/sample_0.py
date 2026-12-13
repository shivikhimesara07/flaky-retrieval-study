import pytest
from unittest.mock import MagicMock
from parso import load_grammar, parse


# --- Fixtures ---

@pytest.fixture
def mock_grammar():
    """Fixture for a mock Grammar object."""
    mock = MagicMock()
    # Define a standard return value for the parsing process
    mock.parse.return_value = {"result": "parsed_tree"}
    return mock


@pytest.fixture
def mock_load_grammar(monkeypatch):
    """Mocks parso.load_grammar to return a mock Grammar instance."""
    mock_g = MagicMock()
    # The mock grammar must have a 'parse' method
    mock_g.parse = MagicMock(return_value={"mock_parsed_result"})
    
    # Set the side effect on the real function
    def side_effect(version=None):
        return mock_g
    
    monkeypatch.setattr(load_grammar, '__call__', side_effect)
    return mock_g


# --- Test Cases ---

def test_parse_basic_success(mock_load_grammar):
    """Test that parse successfully delegates to load_grammar and then to grammar.parse."""
    
    # 1. Call parse with standard arguments
    result = parse("some code", arg1=1, arg2=2)
    
    # 2. Assert the outcome
    assert result == {"mock_parsed_result"}
    
    # 3. Verify the flow
    # Check that load_grammar was called with default arguments
    load_grammar.assert_called_once_with(version=None)
    
    # Check that the returned grammar's parse method was called correctly
    mock_load_grammar.parse.assert_called_once_with("some code", arg1=1, arg2=2)


def test_parse_with_version(mock_load_grammar):
    """Test that parse correctly uses the version provided in kwargs."""
    
    test_version = "v2.1"
    
    # 1. Call parse with version
    result = parse(code="test", version=test_version, debug=True)
    
    # 2. Assert the outcome
    assert result == {"mock_parsed_result"}
    
    # 3. Verify the flow
    # Check that load_grammar was called with the specified version
    load_grammar.assert_called_once_with(version=test_version)
    
    # Check that the resulting grammar's parse method was called correctly
    mock_load_grammar.parse.assert_called_once_with("test", debug=True)


def test_parse_no_arguments(mock_load_grammar):
    """Test parsing when no arguments are provided (code=None, kwargs={})."""
    
    # 1. Call parse
    result = parse()
    
    # 2. Assert the outcome
    assert result == {"mock_parsed_result"}
    
    # 3. Verify the flow
    # Check that load_grammar was called with default arguments
    load_grammar.assert_called_once_with(version=None)
    
    # Check that the grammar was called with None and no extra kwargs
    mock_load_grammar.parse.assert_called_once_with(None)


def test_parse_propagates_parsing_error(mock_load_grammar):
    """Test that if grammar.parse fails, the error is propagated."""
    
    expected_error = ValueError("Parsing failed due to syntax error.")
    
    # Configure the mock parse method to raise an error
    mock_load_grammar.parse.side_effect = expected_error
    
    # Use pytest.raises context manager to catch the expected exception
    with pytest.raises(ValueError, match="Parsing failed"):
        parse("bad code", version="test")
        
    # Verify the flow
    load_grammar.assert_called_once()


def test_parse_propagates_load_grammar_error(monkeypatch):
    """Test that if load_grammar fails, the exception is raised before parsing begins."""
    
    # Mock the dependency
    def failing_load_grammar(version=None):
        raise RuntimeError("Could not load required grammar.")

    monkeypatch.setattr(load_grammar, '__call__', failing_load_grammar)

    # Use pytest.raises context manager to catch the expected exception
    with pytest.raises(RuntimeError, match="Could not load required grammar"):
        parse(code="some code")

    # Note: We don't need to check mock_load_grammar.parse since it was never called.
