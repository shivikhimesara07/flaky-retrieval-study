import pytest
from unittest.mock import MagicMock, patch
from parso import parse # The function under test

@pytest.fixture
def mock_grammar():
    """Fixture to create a mock grammar object."""
    mock = MagicMock()
    # Ensure the mock grammar has a 'parse' method
    mock.parse.return_value = {"result": "parsed successfully"}
    return mock

@pytest.fixture
def mock_load_grammar(mocker, mock_grammar):
    """Fixture to mock the load_grammar function."""
    # We need to patch load_grammar where it is used (inside parso.__init__.py)
    # Assuming 'parso' is the module we are testing
    mock_load_grammar = mocker.patch("parso.load_grammar")
    mock_load_grammar.return_value = mock_grammar
    return mock_load_grammar

def test_parse_success_no_version(mock_load_grammar, mock_grammar):
    """Test that parse successfully calls load_grammar and then uses the resulting grammar."""
    code = "def test(): pass"
    
    result = parse(code=code)

    # 1. Check load_grammar call
    mock_load_grammar.assert_called_once_with(version=None)
    
    # 2. Check grammar.parse call
    mock_grammar.parse.assert_called_once_with(code, **{})
    
    # 3. Check return value
    assert result == {"result": "parsed successfully"}

def test_parse_success_with_version(mock_load_grammar, mock_grammar):
    """Test that parse passes the 'version' argument to load_grammar."""
    code = "some code"
    version = "v1.0"
    
    result = parse(code, version=version)

    # 1. Check load_grammar call
    mock_load_grammar.assert_called_once_with(version=version)
    
    # 2. Check grammar.parse call
    mock_grammar.parse.assert_called_once_with(code, **{})
    
    # 3. Check return value
    assert result == {"result": "parsed successfully"}

def test_parse_passes_extra_kwargs(mock_load_grammar, mock_grammar):
    """Test that arbitrary keyword arguments are passed through to grammar.parse."""
    code = "some code"
    extra_kwarg = "test_data"
    
    # Set a specific mock return value to check for consistency
    expected_result = {"status": "OK"}
    mock_grammar.parse.return_value = expected_result

    # Call parse with extra kwargs
    result = parse(code, extra_kwarg=extra_kwarg, another_kwarg=123)

    # 1. Check load_grammar call (should not receive the extra kwargs)
    mock_load_grammar.assert_called_once_with(version=None)

    # 2. Check grammar.parse call (must receive the extra kwargs)
    mock_grammar.parse.assert_called_once_with(
        code, 
        extra_kwarg=extra_kwarg, 
        another_kwarg=123
    )

    # 3. Check return value
    assert result == expected_result

def test_parse_handles_none_code(mock_load_grammar, mock_grammar):
    """Test that parse works correctly when the code argument is None."""
    code = None
    
    # Set a specific mock return value
    expected_result = {"status": "empty"}
    mock_grammar.parse.return_value = expected_result
    
    result = parse(code)
    
    # 1. Check grammar.parse call
    mock_grammar.parse.assert_called_once_with(None, **{})
    
    # 2. Check return value
    assert result == expected_result

def test_parse_ignores_version_if_not_passed(mock_load_grammar, mock_grammar):
    """Ensure that if 'version' is not passed as a keyword argument, it defaults correctly."""
    code = "some code"
    
    # The mock_load_grammar fixture handles the return value, but we ensure the call is correct.
    parse(code=code)
    
    # Check that the version parameter passed to load_grammar was None
    mock_load_grammar.assert_called_once_with(version=None)
