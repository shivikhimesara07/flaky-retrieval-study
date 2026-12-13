import pytest
from unittest.mock import MagicMock, patch
from parso import parse

# Helper class/mocking structure since we don't have the full project setup
# but we need to ensure the test structure is correct.

def test_parse_success_no_version():
    """
    Tests that parse successfully loads a default grammar and executes the parse.
    """
    # Mock the grammar object that load_grammar returns
    mock_grammar = MagicMock()
    mock_grammar.parse.return_value = {"result": "parsed_data"}

    # Patch parso.load_grammar to return our mock grammar
    with patch('parso.load_grammar') as mock_load:
        mock_load.return_value = mock_grammar

        # Test case 1: code provided, no version specified
        result = parse(code="some_code")
        
        # Assertions
        mock_load.assert_called_once()
        assert result == {"result": "parsed_data"}
        # Check that the mock grammar's parse method was called correctly
        mock_grammar.parse.assert_called_once_with("some_code", **{})

def test_parse_success_with_version():
    """
    Tests that parse loads a specific version of the grammar and uses it.
    """
    version = '1.0.0'
    mock_grammar = MagicMock()
    mock_grammar.parse.return_value = {"result": "versioned_data"}

    with patch('parso.load_grammar') as mock_load:
        mock_load.return_value = mock_grammar

        # Test case 2: code provided, version specified
        result = parse(code="some_code", version=version)

        # Assertions
        mock_load.assert_called_once_with(version=version)
        assert result == {"result": "versioned_data"}
        # Check that the mock grammar's parse method was called correctly
        mock_grammar.parse.assert_called_once_with("some_code", **{})


def test_parse_success_with_other_kwargs():
    """
    Tests that parse correctly passes extra keyword arguments to the underlying grammar.parse call.
    """
    mock_grammar = MagicMock()
    mock_grammar.parse.return_value = {"result": "kwargs_data"}
    
    test_kwargs = {'options': 'strict', 'context': 'test'}
    
    with patch('parso.load_grammar') as mock_load:
        mock_load.return_value = mock_grammar

        # Test case: no code, but extra kwargs provided
        result = parse(code=None, **test_kwargs)

        # Assertions
        mock_load.assert_called_once_with(version=None)
        assert result == {"result": "kwargs_data"}
        
        # Check that the extra kwargs were passed through to the grammar's parse method
        mock_grammar.parse.assert_called_once_with(None, **test_kwargs)

def test_parse_handles_version_removal():
    """
    Tests that 'version' is removed from the kwargs before being passed to the final parse call.
    """
    mock_grammar = MagicMock()
    mock_grammar.parse.return_value = {"result": "test"}

    # We need to spy on the kwargs passed to the final grammar.parse call
    with patch('parso.load_grammar') as mock_load:
        mock_load.return_value = mock_grammar

        # Call parse with version
        parse(code="some_code", version="1.0.0", secret=True)
        
        # Assert that the final call to mock_grammar.parse did NOT include 'version'
        # We can't easily inspect the mock's internal calls, so we check the state of the mock_grammar object
        
        # Re-run the test structure to capture the exact call arguments
        mock_grammar_spy = MagicMock()
        mock_grammar_spy.parse.side_effect = lambda c, **kws: {"result": "test"}
        
        with patch('parso.load_grammar') as mock_load_spy:
            mock_load_spy.return_value = mock_grammar_spy
            
            parse(code="some_code", version="1.0.0", secret=True)
            
            # Check the arguments of the final parse call
            args, kwargs = mock_grammar_spy.parse.call_args[0]
            assert 'version' not in kwargs

def test_parse_error_if_load_grammar_fails():
    """
    Tests that if load_grammar raises an exception, parse propagates it.
    """
    expected_error = RuntimeError("Grammar not found")

    with patch('parso.load_grammar') as mock_load:
        mock_load.side_effect = expected_error

        with pytest.raises(RuntimeError) as excinfo:
            parse(code="some_code")

        assert str(excinfo.value) == "Grammar not found"
