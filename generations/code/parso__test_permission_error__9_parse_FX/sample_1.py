import pytest
from unittest.mock import Mock, MagicMock
from parso import parse, load_grammar

# Fixture to simulate the grammar object returned by load_grammar
@pytest.fixture
def mock_grammar():
    mock = MagicMock()
    return mock

# Test case 1: Basic successful parsing with code
def test_parse_success_with_code(mock_grammar):
    code_to_parse = "a = 1"
    expected_result = {"parsed": True}

    # Configure the mock grammar's parse method
    mock_grammar.parse.return_value = expected_result

    # Call the function under test
    result = parse(code=code_to_parse)

    # Assertions
    assert result == expected_result
    mock_grammar.parse.assert_called_once_with(code_to_parse)

# Test case 2: Basic successful parsing without code
def test_parse_success_no_code(mock_grammar):
    expected_result = {"parsed": False}

    # Configure the mock grammar's parse method
    mock_grammar.parse.return_value = expected_result

    # Call the function under test
    result = parse()

    # Assertions
    assert result == expected_result
    mock_grammar.parse.assert_called_once_with(None)

# Test case 3: Passing version correctly to load_grammar
def test_parse_passes_version_to_load_grammar(mock_grammar):
    test_version = "1.2.3"

    # Patch load_grammar to return our mock grammar
    with load_grammar as mock_load_grammar:
        mock_load_grammar.return_value = mock_grammar

        # Call parse with the version keyword
        parse(version=test_version)

        # Assert that load_grammar was called with the correct version
        mock_load_grammar.assert_called_once_with(version=test_version)

# Test case 4: Forwarding additional keyword arguments (kwargs)
def test_parse_forwards_kwargs_to_grammar_parse(mock_grammar):
    test_kwargs = {"cache": True, "diff_cache": False, "some_other_arg": 42}
    expected_result = {"parsed": "kwargs_passed"}

    # Configure the mock grammar's parse method
    mock_grammar.parse.return_value = expected_result

    # Call the function under test, passing kwargs
    result = parse(code="test", **test_kwargs)

    # Assertions
    assert result == expected_result
    # Check that parse was called with the code and all original kwargs
    mock_grammar.parse.assert_called_once_with("test", **test_kwargs)

# Test case 5: Handling version extraction and forwarding remaining kwargs
def test_parse_handles_version_and_forwards_remaining_kwargs(mock_grammar):
    test_version = "1.0"
    remaining_kwargs = {"cache": True}
    full_kwargs = {**remaining_kwargs, "version": test_version}
    expected_result = {"parsed": "mixed_call"}

    # Patch load_grammar
    with load_grammar as mock_load_grammar:
        mock_load_grammar.return_value = mock_grammar

        # Call parse with combined kwargs
        result = parse(code="test", **full_kwargs)

        # 1. Check load_grammar call (version should be extracted)
        mock_load_grammar.assert_called_once_with(version=test_version)

        # 2. Check grammar.parse call (version should be gone, remaining kwargs used)
        mock_grammar.parse.assert_called_once_with("test", **remaining_kwargs)
        assert result == expected_result
