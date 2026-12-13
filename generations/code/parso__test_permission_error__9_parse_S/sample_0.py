import pytest
from unittest import mock
from parso import parse
from parso.grammar import Grammar

@pytest.fixture
def mock_grammar() -> mock.MagicMock:
    """Fixture to provide a mock Grammar object."""
    mock_g = mock.MagicMock(spec=Grammar)
    return mock_g

def test_parse_successful_execution(mock_grammar):
    """Test that parse successfully delegates to load_grammar and then to grammar.parse."""
    # Setup the mock to simulate the sequence: parse -> load_grammar -> grammar.parse
    with mock.patch('parso.load_grammar') as mock_load_grammar:
        mock_load_grammar.return_value = mock_grammar

        # 1. Define the expected result of the parsing
        expected_tree = {"data": "test_result"}
        mock_grammar.parse.return_value = expected_tree

        # 2. Execute the function under test
        result = parse("some_code.py", some_other_kwarg="value")

        # 3. Assertions
        # Check that load_grammar was called correctly (no version specified)
        mock_load_grammar.assert_called_once_with(version=None)
        # Check that grammar.parse was called with the correct arguments
        mock_grammar.parse.assert_called_once_with("some_code.py", some_other_kwarg="value")
        # Check the final return value
        assert result == expected_tree

def test_parse_with_version_specifier(mock_grammar):
    """Test that parse correctly handles the 'version' keyword argument."""
    version_str = "10.0.1"
    
    with mock.patch('parso.load_grammar') as mock_load_grammar:
        mock_load_grammar.return_value = mock_grammar

        # Execute
        result = parse("some_code.py", version=version_str, another_kwarg="x")

        # Assertions
        # Check that load_grammar was called with the specific version
        mock_load_grammar.assert_called_once_with(version=version_str)
        # Check that grammar.parse was called with the remaining arguments
        mock_grammar.parse.assert_called_once_with("some_code.py", another_kwarg="x")
        assert result is not None

def test_parse_handles_none_code(mock_grammar):
    """Test that parse can handle code=None."""
    with mock.patch('parso.load_grammar') as mock_load_grammar:
        mock_load_grammar.return_value = mock_grammar

        # Execute
        result = parse(code=None, extra_kwarg=1)

        # Assertions
        mock_grammar.parse.assert_called_once_with(None, extra_kwarg=1)
        assert result is not None

def test_parse_delegates_kwargs_to_grammar_parse(mock_grammar):
    """Test that all non-consumed kwargs are passed through to grammar.parse."""
    test_code = "hello"
    extra_args = {"arg1": 1, "arg2": "two"}

    with mock.patch('parso.load_grammar') as mock_load_grammar:
        mock_load_grammar.return_value = mock_grammar

        # Execute
        parse(test_code, **extra_args)

        # Assertions
        # Check that the full dictionary of extra arguments was passed
        mock_grammar.parse.assert_called_once_with(test_code, **extra_args)

def test_parse_error_propagation_from_load_grammar(mock_grammar):
    """
    Test that if load_grammar fails, the error is propagated by parse.
    (This test verifies the call chain correctly handles exceptions from dependencies).
    """
    expected_error = RuntimeError("Grammar loading failed!")

    # Setup the mock to raise an exception during the load step
    with mock.patch('parso.load_grammar') as mock_load_grammar:
        mock_load_grammar.side_effect = expected_error

        with pytest.raises(RuntimeError) as excinfo:
            parse("some_code.py")

        assert "Grammar loading failed!" in str(excinfo.value)

def test_parse_handles_empty_args(mock_grammar):
    """Test the case where parse is called with no arguments."""
    with mock.patch('parso.load_grammar') as mock_load_grammar:
        mock_load_grammar.return_value = mock_grammar

        # Execute
        result = parse()

        # Assertions
        # Check that grammar.parse was called with None for code and no other args
        mock_grammar.parse.assert_called_once_with(None)
        assert result is not None
