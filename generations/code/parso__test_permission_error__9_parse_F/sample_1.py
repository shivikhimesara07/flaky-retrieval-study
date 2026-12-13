import pytest
from unittest.mock import MagicMock, Mock
from parso import load_grammar, parse


def test_parse_basic_functionality(mocker):
    """
    Tests that parse loads the correct grammar and passes arguments through.
    """
    # 1. Setup the mock grammar object
    mock_grammar = MagicMock()
    # Ensure the mock grammar's parse method returns a fixed result
    mock_grammar.parse.return_value = {"status": "parsed_successfully"}

    # 2. Mock load_grammar to return our mock grammar
    mocker.patch("parso.load_grammar").return_value = mock_grammar

    code = "some code"
    expected_result = {"status": "parsed_successfully"}

    # 3. Call the function under test
    result = parse(code=code, some_arg=123)

    # 4. Assertions
    # Check that load_grammar was called (with no version argument initially)
    load_grammar.assert_called_once()

    # Check that the grammar's parse method was called with the correct arguments
    mock_grammar.parse.assert_called_once_with(
        code, some_arg=123
    )
    assert result == expected_result


def test_parse_with_version_argument(mocker):
    """
    Tests that parse uses the 'version' argument to load the correct grammar.
    """
    target_version = "1.2.3"

    # 1. Setup the mock grammar object
    mock_grammar = MagicMock()
    mock_grammar.parse.return_value = None

    # 2. Mock load_grammar to return our mock grammar
    mocker.patch("parso.load_grammar").return_value = mock_grammar

    # 3. Call the function under test, passing the version via kwargs
    parse(code="test", version=target_version, another_arg=True)

    # 4. Assertions
    # Check that load_grammar was called with the specified version
    load_grammar.assert_called_once_with(version=target_version)

    # Check that the grammar was subsequently called
    mock_grammar.parse.assert_called_once()


def test_parse_with_no_version_argument(mocker):
    """
    Tests that parse handles the case where no version is provided (uses default).
    """
    # 1. Setup the mock grammar object
    mock_grammar = MagicMock()
    mock_grammar.parse.return_value = None

    # 2. Mock load_grammar to return our mock grammar
    mocker.patch("parso.load_grammar").return_value = mock_grammar

    # 3. Call the function under test without version
    parse(code="test")

    # 4. Assertions
    # Check that load_grammar was called with version=None
    load_grammar.assert_called_once_with(version=None)


def test_parse_handles_none_code(mocker):
    """
    Tests the behavior when code is None (e.g., if parsing a file path).
    """
    # 1. Setup the mock grammar object
    mock_grammar = MagicMock()
    mock_grammar.parse.return_value = {"status": "file_parsed"}

    # 2. Mock load_grammar to return our mock grammar
    mocker.patch("parso.load_grammar").return_value = mock_grammar

    # 3. Call the function under test with code=None
    result = parse(code=None, file_path="test.py")

    # 4. Assertions
    mock_grammar.parse.assert_called_once_with(
        None, file_path="test.py"
    )
    assert result == {"status": "file_parsed"}


def test_parse_keyword_argument_propagation(mocker):
    """
    Tests that all keyword arguments (except 'version') are correctly passed to Grammar.parse.
    """
    target_version = "beta"
    mock_grammar = MagicMock()
    mock_grammar.parse.return_value = True

    # Mock load_grammar
    mocker.patch("parso.load_grammar").return_value = mock_grammar

    # Define complex arguments
    args_to_pass = {
        'diff_cache': True,
        'strict': False,
        'options': [1, 2]
    }

    # Call the function
    parse(
        code="code",
        version=target_version,
        **args_to_pass
    )

    # Assertions
    # Check that load_grammar received the version
    load_grammar.assert_called_once_with(version=target_version)

    # Check that the mock grammar was called with all non-version kwargs
    mock_grammar.parse.assert_called_once_with(
        "code",
        diff_cache=True,
        strict=False,
        options=[1, 2]
    )
