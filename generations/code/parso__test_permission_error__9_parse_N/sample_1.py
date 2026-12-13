import pytest
from unittest.mock import MagicMock, patch
import sys
import os

# Ensure parso can be imported correctly if running outside the project structure
# For the purpose of this test file, we assume the project structure is set up
# or we mock the required internal functions.

# We need to mock the internal dependencies of parso
# We will assume the structure where parso.__init__.py is accessible.

# Temporarily add the parent directory to sys.path if needed,
# but for a standard pytest setup, imports should work.

# Since we cannot access the actual parso internal structure (like load_grammar)
# without the full project context, we must mock the dependencies of the module
# where `parse` lives.

# If parso is installed, we can import it:
try:
    from parso import parse
    # We also need to mock load_grammar which is called internally
    # We must patch where it is used: 'parso.__init__.load_grammar'
    @patch('parso.load_grammar')
    def test_parse_success_basic(mock_load_grammar):
        """Tests successful parsing when only code is provided."""
        # Setup mock grammar
        mock_grammar = MagicMock()
        mock_load_grammar.return_value = mock_grammar

        test_code = "some code"
        expected_result = {"data": "parsed"}

        # Mock the Grammar.parse method
        mock_grammar.parse.return_value = expected_result

        # Execute the function under test
        result = parse(test_code)

        # Assertions
        assert result == expected_result
        # Check if load_grammar was called
        mock_load_grammar.assert_called_once()
        # Check if the mock grammar was used
        mock_grammar.parse.assert_called_once_with(test_code, **{})

    @patch('parso.load_grammar')
    def test_parse_success_with_kwargs(mock_load_grammar):
        """Tests successful parsing when additional keyword arguments are provided."""
        mock_grammar = MagicMock()
        mock_load_grammar.return_value = mock_grammar

        test_code = "more code"
        test_kwargs = {"setting": "value", "mode": "strict"}
        expected_result = {"status": "ok"}

        mock_grammar.parse.return_value = expected_result

        # Execute the function under test
        result = parse(test_code, **test_kwargs)

        # Assertions
        assert result == expected_result
        # Check that the kwargs were passed through to the grammar.parse method
        mock_grammar.parse.assert_called_once_with(test_code, **test_kwargs)

    @patch('parso.load_grammar')
    def test_parse_success_with_version(mock_load_grammar):
        """Tests that the 'version' argument is correctly used to load the grammar."""
        mock_grammar = MagicMock()
        mock_load_grammar.return_value = mock_grammar

        test_code = "minimal code"
        version = "v2.1"
        expected_result = True

        mock_grammar.parse.return_value = expected_result

        # Execute the function under test
        result = parse(test_code, version=version)

        # Assertions
        assert result == expected_result
        # Check that load_grammar was called with the specified version
        mock_load_grammar.assert_called_once_with(version=version)
        # Check that the version argument was removed from kwargs before calling parse
        mock_grammar.parse.assert_called_once_with(test_code, **{})

    @patch('parso.load_grammar')
    def test_parse_none_code(mock_load_grammar):
        """Tests parsing when code is explicitly passed as None."""
        mock_grammar = MagicMock()
        mock_load_grammar.return_value = mock_grammar

        # Execute the function under test
        result = parse(code=None)

        # Assertions
        # The mock Grammar.parse method must be called with None
        mock_grammar.parse.assert_called_once_with(None, **{})

    @patch('parso.load_grammar')
    def test_parse_behavior_when_no_version_or_args_are_provided(mock_load_grammar):
        """Tests the default flow when only code is provided."""
        mock_grammar = MagicMock()
        mock_load_grammar.return_value = mock_grammar

        test_code = "default run"

        # Execute the function under test
        result = parse(test_code)

        # Assertions
        mock_load_grammar.assert_called_once_with(version=None)
        mock_grammar.parse.assert_called_once_with(test_code, **{})

    @patch('parso.load_grammar')
    def test_parse_handles_load_grammar_failure(mock_load_grammar):
        """Tests the behavior if load_grammar raises an exception."""
        # Setup mock load_grammar to raise an error
        mock_load_grammar.side_effect = RuntimeError("Grammar not found")

        with pytest.raises(RuntimeError, match="Grammar not found"):
            # Execute the function under test
            parse("some code")

        # Assertions
        mock_load_grammar.assert_called_once()
