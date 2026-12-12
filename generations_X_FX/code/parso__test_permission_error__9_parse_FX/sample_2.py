import pytest
from unittest.mock import MagicMock, patch
from parso import parse
from parso import load_grammar

@pytest.fixture
def mock_grammar():
    """Fixture providing a mock grammar instance with a parse method."""
    mock = MagicMock()
    # Set a default return value for the parse method
    mock.parse.return_value = {"parsed_result": True}
    return mock

def test_parse_basic_success(mock_grammar):
    """
    Tests successful parsing when no version is specified and no custom kwargs are used.
    """
    # Mock load_grammar to return our mock grammar
    with patch('parso.load_grammar') as mock_loader:
        mock_loader.return_value = mock_grammar

        # Run the function under test
        result = parse(code="test_code")

        # Assertions
        mock_loader.assert_called_once_with(version=None)
        mock_grammar.parse.assert_called_once_with("test_code", **{})
        assert result == {"parsed_result": True}

def test_parse_success_with_version(mock_grammar):
    """
    Tests successful parsing when a version is explicitly passed via kwargs.
    """
    target_version = "v1.2.3"
    
    with patch('parso.load_grammar') as mock_loader:
        mock_loader.return_value = mock_grammar

        # Run the function under test, passing version in kwargs
        result = parse(code="test_code", version=target_version)

        # Assertions
        mock_loader.assert_called_once_with(version=target_version)
        # Ensure the version key is consumed and not passed to grammar.parse
        mock_grammar.parse.assert_called_once_with("test_code", **{})
        assert result == {"parsed_result": True}

def test_parse_success_with_custom_kwargs(mock_grammar):
    """
    Tests that custom keyword arguments are correctly forwarded to the grammar's parse method.
    """
    custom_args = {'options': 'strict', 'debug': True}
    
    with patch('parso.load_grammar') as mock_loader:
        mock_loader.return_value = mock_grammar

        # Run the function under test, passing custom kwargs
        result = parse(code="test_code", **custom_args)

        # Assertions
        mock_loader.assert_called_once_with(version=None)
        # Check that the custom arguments are passed to the internal parse method
        mock_grammar.parse.assert_called_once_with("test_code", **custom_args)
        assert result == {"parsed_result": True}

def test_parse_raises_error_if_grammar_fails(mock_grammar):
    """
    Tests that if the underlying grammar parsing fails, the failure is propagated.
    """
    expected_error = ValueError("Syntax error occurred")
    mock_grammar.parse.side_effect = expected_error

    with patch('parso.load_grammar') as mock_loader:
        mock_loader.return_value = mock_grammar

        # Assert that calling parse raises the expected error
        with pytest.raises(ValueError) as excinfo:
            parse(code="bad_code")
        
        assert "Syntax error occurred" in str(excinfo.value)
        mock_grammar.parse.assert_called_once()

def test_parse_handles_none_code(mock_grammar):
    """
    Tests calling parse when the code input is None.
    """
    with patch('parso.load_grammar') as mock_loader:
        mock_loader.return_value = mock_grammar
        
        # Run the function with code=None
        result = parse(code=None)
        
        # Assertions
        mock_grammar.parse.assert_called_once_with(None, **{})
        assert result == {"parsed_result": True}
