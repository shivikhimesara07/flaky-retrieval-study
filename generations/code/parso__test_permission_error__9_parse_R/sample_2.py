import pytest
from unittest.mock import Mock, patch
import parso

# We need a mock Grammar object to simulate the behavior of the object returned by load_grammar
def create_mock_grammar():
    mock_grammar = Mock()
    # Ensure the mock grammar has a .parse method
    mock_grammar.parse.return_value = {"tree": "mocked_tree"}
    return mock_grammar

@patch('parso.load_grammar')
def test_parse_successful_execution(mock_load_grammar):
    """
    Tests that parse successfully loads the grammar and executes the parsing step.
    """
    # 1. Setup: Configure the mock grammar
    mock_grammar = create_mock_grammar()
    mock_load_grammar.return_value = mock_grammar

    # 2. Execution
    code = "def foo(): pass"
    result = parso.parse(code=code)

    # 3. Assertions
    # Check that load_grammar was called
    mock_load_grammar.assert_called_once_with(version=None)
    # Check that the grammar was called with the correct code
    mock_grammar.parse.assert_called_once_with(code, **{})
    # Check the final result
    assert result == {"tree": "mocked_tree"}

@patch('parso.load_grammar')
def test_parse_with_version(mock_load_grammar):
    """
    Tests that the 'version' keyword argument is passed correctly to load_grammar
    and subsequently used by the parsing process.
    """
    expected_version = '1.2.3'
    mock_grammar = create_mock_grammar()
    mock_load_grammar.return_value = mock_grammar

    # Execution
    result = parso.parse("code", version=expected_version)

    # Assertions
    # Check that load_grammar received the correct version
    mock_load_grammar.assert_called_once_with(version=expected_version)
    # Check that the parsing was successful
    assert result == {"tree": "mocked_tree"}

@patch('parso.load_grammar')
def test_parse_with_extra_kwargs(mock_load_grammar):
    """
    Tests that arbitrary keyword arguments (other than 'version') are passed
    through to the underlying grammar.parse method.
    """
    mock_grammar = create_mock_grammar()
    mock_load_grammar.return_value = mock_grammar
    extra_args = {'strict': True, 'options': [1, 2]}

    # Execution
    parso.parse("code", **extra_args)

    # Assertions
    # Check that the mock grammar.parse received the extra arguments
    mock_grammar.parse.assert_called_once_with("code", strict=True, options=[1, 2])

@patch('parso.load_grammar')
def test_parse_propagates_load_grammar_exceptions(mock_load_grammar):
    """
    Tests that if load_grammar fails (e.g., due to unknown version),
    the exception is correctly propagated by parse().
    """
    # Setup the mock to raise an exception
    expected_exception = ValueError("Grammar not found")
    mock_load_grammar.side_effect = expected_exception

    # Execution and Assertion
    with pytest.raises(ValueError, match="Grammar not found"):
        parso.parse("code", version='unknown_version')

@patch('parso.load_grammar')
def test_parse_with_no_code_and_no_args(mock_load_grammar):
    """
    Tests the behavior when calling parse() with no arguments.
    """
    mock_grammar = create_mock_grammar()
    mock_load_grammar.return_value = mock_grammar

    # Execution
    result = parso.parse()

    # Assertions
    # load_grammar should be called with no version
    mock_load_grammar.assert_called_once_with(version=None)
    # parse should be called with no code and no extra kwargs
    mock_grammar.parse.assert_called_once_with(None, **{})
    assert result == {"tree": "mocked_tree"}
