import pytest
from unittest.mock import MagicMock
from parso import load_grammar, parse
from parso.grammar import Grammar # Assuming Grammar is importable for type hinting/mocking structure

# We need to mock the external dependencies (load_grammar and the Grammar object itself)
# to isolate the 'parse' function under test.

@pytest.fixture
def mock_grammar():
    """Fixture for a mock Grammar object."""
    mock = MagicMock(spec=Grammar)
    return mock

@pytest.fixture
def mock_load_grammar(mocker):
    """Fixture to patch load_grammar."""
    return mocker.patch('parso.load_grammar')

def test_parse_success_with_code(mock_load_grammar, mock_grammar):
    """
    Test case: Successful parsing when code is provided.
    """
    # Setup: Make load_grammar return the mock grammar
    mock_load_grammar.return_value = mock_grammar
    
    test_code = "some code input"
    expected_result = {"parsed": True}
    
    # Setup: Define the return value of the grammar's parse method
    mock_grammar.parse.return_value = expected_result
    
    # Execution
    result = parse(test_code, some_other_arg=123)
    
    # Assertions
    # 1. Check if load_grammar was called
    mock_load_grammar.assert_called_once()
    # 2. Check if the resulting grammar was used
    mock_grammar.parse.assert_called_once_with(test_code, some_other_arg=123)
    # 3. Check the final return value
    assert result == expected_result

def test_parse_success_without_code(mock_load_grammar, mock_grammar):
    """
    Test case: Successful parsing when code is None.
    """
    mock_load_grammar.return_value = mock_grammar
    
    # Execution
    result = parse(code=None, debug=True)
    
    # Assertions
    mock_grammar.parse.assert_called_once_with(None, debug=True)
    # We need a mock return value for the final assertion
    mock_grammar.parse.return_value = "OK"
    result = parse(None, debug=True)
    assert result == "OK"

def test_parse_with_version_argument(mock_load_grammar, mock_grammar):
    """
    Test case: Ensure the version argument is handled by load_grammar
    and not passed to grammar.parse.
    """
    test_version = "v1.2.3"
    mock_load_grammar.return_value = mock_grammar

    # Execution
    parse(code="x", version=test_version, mode="fast")
    
    # Assertions
    # 1. Check that load_grammar was called with the version
    mock_load_grammar.assert_called_once_with(version=test_version)
    # 2. Check that grammar.parse was called without the version
    mock_grammar.parse.assert_called_once_with("x", mode="fast")

def test_parse_handles_load_grammar_failure(mock_load_grammar):
    """
    Test case: If load_grammar fails, parse should re-raise the exception.
    """
    target_exception = ValueError("Grammar not found")
    mock_load_grammar.side_effect = target_exception
    
    # Execution and Assertion
    with pytest.raises(ValueError) as excinfo:
        parse(code="x")
    
    assert "Grammar not found" in str(excinfo.value)

def test_parse_forwarding_kwargs(mock_load_grammar, mock_grammar):
    """
    Test case: Ensure all non-version kwargs are correctly forwarded
    to the underlying grammar.parse method.
    """
    test_args = {'cache': True, 'diff_cache': True, 'context': 'test'}
    mock_load_grammar.return_value = mock_grammar

    # Execution
    parse(code="some code", **test_args)
    
    # Assertions
    # Check if the grammar was called with all original kwargs (minus 'version')
    mock_grammar.parse.assert_called_once_with("some code", **test_args)
