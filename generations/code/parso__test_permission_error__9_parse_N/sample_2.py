import pytest
from unittest.mock import MagicMock, patch

# Import the function under test and its dependencies
from parso import parse
# We need to patch the dependency load_grammar, which is likely defined in parso.__init__.py
# We assume load_grammar is accessible within the scope where parse is defined (parso.__init__.py)
# If we were running this outside the package structure, we might need to adjust the patch target.
# For simplicity in this exercise, we assume the target is 'parso.__init__.load_grammar'.

@pytest.fixture
def mock_grammar():
    """Fixture to provide a mock Grammar object."""
    return MagicMock()

@pytest.fixture
def mock_load_grammar(mocker):
    """Fixture to patch and control load_grammar."""
    # The target path for patching must match where load_grammar is looked up
    return mocker.patch('parso.__init__.load_grammar')

def test_parse_basic_success(mock_load_grammar, mock_grammar):
    """Test that parse successfully uses the returned grammar to parse the code."""
    mock_load_grammar.return_value = mock_grammar
    test_code = "a = 1"
    expected_result = {"status": "ok"}
    mock_grammar.parse.return_value = expected_result

    result = parse(test_code)

    # Assertions
    mock_load_grammar.assert_called_once_with(version=None)
    mock_grammar.parse.assert_called_once_with(test_code, **{})
    assert result == expected_result

def test_parse_with_version(mock_load_grammar, mock_grammar):
    """Test that the 'version' keyword argument is correctly passed to load_grammar."""
    mock_load_grammar.return_value = mock_grammar
    version_str = "v1.2"

    # Call parse, passing 'version' as a keyword argument
    result = parse(version=version_str)

    # Assertions
    mock_load_grammar.assert_called_once_with(version=version_str)
    # We must ensure that no extra arguments were accidentally passed to parse
    mock_grammar.parse.assert_called_once_with(None, **{})
    assert result == mock_grammar.parse.return_value

def test_parse_none_code(mock_load_grammar, mock_grammar):
    """Test that parse handles code=None correctly."""
    mock_load_grammar.return_value = mock_grammar
    result = parse(code=None)

    # Assertions
    mock_load_grammar.assert_called_once_with(version=None)
    mock_grammar.parse.assert_called_once_with(None, **{})

def test_parse_with_extra_kwargs(mock_load_grammar, mock_grammar):
    """Test that remaining keyword arguments (other than 'version') are passed to grammar.parse."""
    mock_load_grammar.return_value = mock_grammar
    test_code = "test code"
    extra_args = {"options": True, "debug": False}

    # Call parse, passing both version and extra args
    result = parse(test_code, version="v1", **extra_args)

    # Assertions
    # 1. Check load_grammar was called with 'version'
    mock_load_grammar.assert_called_once_with(version="v1")

    # 2. Check grammar.parse received the extra arguments
    mock_grammar.parse.assert_called_once_with(test_code, **extra_args)
    assert result == mock_grammar.parse.return_value

def test_parse_with_all_args(mock_load_grammar, mock_grammar):
    """Test the complete flow: code, version, and extra kwargs."""
    mock_load_grammar.return_value = mock_grammar
    test_code = "final code"
    version_str = "v2"
    extra_args = {"strict": True}

    # Call parse
    result = parse(test_code, version=version_str, **extra_args)

    # Assertions
    mock_load_grammar.assert_called_once_with(version=version_str)
    mock_grammar.parse.assert_called_once_with(test_code, **extra_args)
    assert result == mock_grammar.parse.return_value
