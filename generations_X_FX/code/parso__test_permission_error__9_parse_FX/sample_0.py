import pytest
from unittest.mock import MagicMock, patch
from parso import parse

# Fixture for a mock grammar object
@pytest.fixture
def mock_grammar():
    mock_g = MagicMock()
    # Ensure the mock grammar has a parse method
    mock_g.parse = MagicMock()
    return mock_g

def test_parse_basic_success(mock_grammar):
    """Tests successful parsing when code is provided."""
    mock_grammar.parse.return_value = "Parsed Result"
    
    # Mock load_grammar to return our mock grammar
    with patch('parso.load_grammar') as mock_load:
        mock_load.return_value = mock_grammar
        
        code_to_parse = "if x > 0:"
        result = parse(code=code_to_parse)
        
        assert result == "Parsed Result"
        
        # Verify that load_grammar was called without version
        mock_load.assert_called_once_with(version=None)
        # Verify that the grammar's parse method was called correctly
        mock_grammar.parse.assert_called_once_with(code_to_parse)

def test_parse_no_code(mock_grammar):
    """Tests parsing when no code is provided."""
    mock_grammar.parse.return_value = "Empty Result"
    
    with patch('parso.load_grammar') as mock_load:
        mock_load.return_value = mock_grammar
        
        result = parse()
        
        assert result == "Empty Result"
        
        # Verify that grammar.parse was called with None for code
        mock_grammar.parse.assert_called_once_with(None)

def test_parse_with_extra_kwargs(mock_grammar):
    """Tests that additional kwargs are passed through to grammar.parse."""
    mock_grammar.parse.return_value = "Processed Result"
    extra_args = {'strict': True, 'indent': 4}
    
    with patch('parso.load_grammar') as mock_load:
        mock_load.return_value = mock_grammar
        
        result = parse(code="test", **extra_args)
        
        assert result == "Processed Result"
        
        # Ensure the extra arguments were passed to the internal parse method
        mock_grammar.parse.assert_called_once_with("test", strict=True, indent=4)

def test_parse_with_version_argument(mock_grammar):
    """Tests that the 'version' keyword argument is passed to load_grammar."""
    expected_version = "1.2.3"
    
    with patch('parso.load_grammar') as mock_load:
        mock_load.return_value = mock_grammar
        
        parse(version=expected_version)
        
        # Verify that load_grammar received the version correctly
        mock_load.assert_called_once_with(version=expected_version)
        
        # Also ensure grammar.parse was called without the version argument
        mock_grammar.parse.assert_called_once_with(None)

def test_parse_with_version_and_kwargs(mock_grammar):
    """Tests that version is handled correctly and other kwargs are passed through."""
    expected_version = "v2"
    extra_args = {'skip_check': True}
    
    with patch('parso.load_grammar') as mock_load:
        mock_load.return_value = mock_grammar
        
        result = parse(code="code", version=expected_version, **extra_args)
        
        assert result == "Parsed Result" # Assuming default return value for mock
        
        # 1. Check load_grammar call
        mock_load.assert_called_once_with(version=expected_version)
        
        # 2. Check grammar.parse call (version should be popped and not passed here)
        mock_grammar.parse.assert_called_once_with("code", skip_check=True)

def test_parse_handles_custom_return_value(mock_grammar):
    """Tests that the function correctly returns the result from the underlying grammar."""
    expected_result = [
        {"type": "statement", "value": 1},
        {"type": "statement", "value": 2}
    ]
    mock_grammar.parse.return_value = expected_result
    
    with patch('parso.load_grammar') as mock_load:
        mock_load.return_value = mock_grammar
        
        result = parse(code="custom code")
        
        assert result == expected_result
