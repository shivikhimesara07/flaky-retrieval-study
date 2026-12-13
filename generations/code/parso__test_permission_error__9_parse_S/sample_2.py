import pytest
from unittest.mock import MagicMock, patch
import parso

# Define a mock grammar object for use in tests
MockGrammar = MagicMock()

def mock_load_grammar(version=None):
    """A mock implementation of load_grammar to control the test environment."""
    if version == 'test_version':
        return MockGrammar
    # Raise an error if an unexpected version is requested, simulating a real failure
    if version is not None:
        raise ValueError("Unknown test version")
    return MockGrammar

@pytest.fixture(autouse=True)
def setup_mock_load_grammar(monkeypatch):
    """Fixture to patch parso.load_grammar globally for all tests."""
    # Patch the dependency in parso's module namespace
    monkeypatch.setattr('parso.load_grammar', mock_load_grammar)

def test_parse_basic_usage_without_version():
    """Test that parse works correctly when no version is specified."""
    test_code = "some code"
    expected_result = {"success": True}
    
    # Configure the mock grammar's parse method
    MockGrammar.parse.return_value = expected_result

    # Call the function under test
    result = parso.parse(test_code)

    # Assertions
    # 1. Check if load_grammar was called (without arguments)
    parso.load_grammar.assert_called_once_with(version=None)
    
    # 2. Check if the grammar was used correctly
    MockGrammar.parse.assert_called_once_with(test_code)
    
    # 3. Check the final returned value
    assert result == expected_result

def test_parse_with_version_argument():
    """Test that parse loads the correct grammar based on the 'version' keyword argument."""
    test_code = "more code"
    test_version = "test_version"
    expected_result = "Parsed successfully with specific version"

    # Configure the mock grammar
    MockGrammar.parse.return_value = expected_result

    # Call the function under test, passing version via kwargs
    result = parso.parse(test_code, version=test_version)

    # Assertions
    # 1. Check if load_grammar was called with the specified version
    parso.load_grammar.assert_called_once_with(version=test_version)
    
    # 2. Check that the underlying grammar was called with the code
    MockGrammar.parse.assert_called_once_with(test_code)
    
    # 3. Check the final returned value
    assert result == expected_result

def test_parse_handles_none_code():
    """Test that parse handles the case where no code is provided (code=None)."""
    test_version = "test_version"
    expected_result = "Parsed successfully with no input"

    MockGrammar.parse.return_value = expected_result

    # Call the function under test
    result = parso.parse(None, version=test_version)

    # Assertions
    # 1. Check that the underlying grammar was called with None
    MockGrammar.parse.assert_called_once_with(None)
    
    # 2. Check the final returned value
    assert result == expected_result

def test_parse_passes_additional_kwargs_through():
    """Test that all non-version keyword arguments are passed to the underlying grammar.parse."""
    test_code = "test"
    test_version = "test_version"
    
    # Extra kwargs that should reach the grammar.parse method
    extra_kwargs = {"limit": 10, "strict": True}
    
    # Configure the mock grammar
    MockGrammar.parse.return_value = "Success"

    # Call the function under test
    result = parso.parse(test_code, version=test_version, **extra_kwargs)

    # Assertions
    # 1. Check that load_grammar was called correctly (this implicitly checks version extraction)
    parso.load_grammar.assert_called_once_with(version=test_version)

    # 2. Check that grammar.parse received the extra arguments
    MockGrammar.parse.assert_called_once_with(test_code, limit=10, strict=True)
    
    # 3. Check the final returned value
    assert result == "Success"

def test_parse_handles_grammar_loading_failure():
    """Test how parse behaves if parso.load_grammar fails."""
    # Since we use a fixture that raises ValueError for unknown versions,
    # we test the case where the version is invalid.
    
    test_version = "unknown_version"
    
    # We expect the exception from load_grammar to propagate through parse.
    with pytest.raises(ValueError, match="Unknown test version"):
        parso.parse(None, version=test_version)
