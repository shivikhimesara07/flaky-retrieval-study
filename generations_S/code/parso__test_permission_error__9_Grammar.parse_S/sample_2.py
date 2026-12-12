import os
import pytest
from pathlib import Path
from typing import Union
from unittest.mock import MagicMock, patch

# Assuming these imports are available in the project environment
from parso.grammar import Grammar
from parso.file_io import FileIO, KnownContentFileIO
from parso.parser import BaseParser
from parso.tree import NodeOrLeaf

# --- Mocking necessary external dependencies for isolated testing ---

# Minimal mock for the generated grammar structure
class MockGrammar:
    pass

# Minimal mock for the parser object returned by BaseParser
class MockParser:
    def __init__(self, grammar, error_recovery, start_nonterminal):
        self.grammar = grammar
        self.error_recovery = error_recovery
        self.start_nonterminal = start_nonterminal

    def parse(self, tokens):
        # Simulate parsing success
        return MockNode()

class MockNode(NodeOrLeaf):
    """A stand-in for the parsed tree node."""
    pass

# Minimal mock for the tokenizer
class MockTokenizer:
    def __init__(self):
        pass

    def __call__(self, lines):
        # Returns a mock list of tokens
        return [f"token_{i}" for i in range(len(lines))]

# --- Fixture Setup ---

@pytest.fixture
def mock_grammar_instance():
    """
    Provides a Grammar instance with mocked dependencies.
    We bypass the actual complex initialization logic by setting internal attributes.
    """
    mock_grammar = MockGrammar()
    mock_tokenizer = MockTokenizer()
    mock_parser = MockParser(mock_grammar, error_recovery=False, start_nonterminal='default_start')

    # Create a dummy Grammar object
    grammar = Grammar(
        text="dummy",
        tokenizer=mock_tokenizer,
        parser=mock_parser
    )
    # Override the internal state with our mocks
    grammar._pgen_grammar = mock_grammar
    grammar._tokenizer = mock_tokenizer
    grammar._parser = mock_parser
    grammar._start_nonterminal = 'default_start'
    grammar._hashed = 'some_hash'
    return grammar

# --- Test Cases ---

def test_parse_requires_input_if_no_file_io(mock_grammar_instance):
    """
    Test that parse raises TypeError if neither code, path, nor file_io is provided.
    """
    # We must ensure the instance state is clean (if possible, though the constructor is complex)
    # Since we rely on the mock setup, we test the entry logic.
    with pytest.raises(TypeError, match="Please provide either code or a path."):
        mock_grammar_instance.parse(code=None, path=None, file_io=None)

def test_parse_handles_string_input(mock_grammar_instance):
    """
    Test successful parsing when input is provided as a string (code).
    """
    code = "def f(): pass"
    result = mock_grammar_instance.parse(code=code)
    assert isinstance(result, MockNode)
    # Assert that the underlying parser was called
    assert mock_grammar_instance._parser.parse.call_count == 1

def test_parse_handles_bytes_input(mock_grammar_instance):
    """
    Test successful parsing when input is provided as bytes (code).
    (Note: The implementation calls python_bytes_to_unicode internally, which should not raise in a successful path).
    """
    code_bytes = b"def f(): pass"
    result = mock_grammar_instance.parse(code=code_bytes)
    assert isinstance(result, MockNode)

def test_parse_handles_path_input(mock_grammar_instance, tmp_path):
    """
    Test successful parsing when input is provided as a file path (path).
    """
    test_file = tmp_path / "test.py"
    test_file.write_text("def f(): pass")

    # We mock FileIO creation slightly, ensuring the path is used
    # Since we cannot fully mock the FileIO creation path, we rely on the fact that
    # the path argument is processed and used to create KnownContentFileIO.
    # We verify the resulting node type.
    result = mock_grammar_instance.parse(path=str(test_file))
    assert isinstance(result, MockNode)

def test_parse_uses_start_symbol_if_provided(mock_grammar_instance):
    """
    Test that the provided start_symbol is correctly passed to the parser.
    """
    custom_symbol = "main_module"
    # We need to ensure the mock parser was re-initialized with the custom symbol
    mock_grammar_instance._parser.reset_mock()
    
    result = mock_grammar_instance.parse(start_symbol=custom_symbol)
    
    # Check that the mock parser received the correct argument
    assert mock_grammar_instance._parser.call_args[1]['start_nonterminal'] == custom_symbol
    assert isinstance(result, MockNode)


def test_parse_raises_not_implemented_when_error_recovery_and_start_symbol_mismatch(mock_grammar_instance):
    """
    Test the specific guard clause: if error_recovery is True, start_symbol must be 'file_input'.
    """
    # Override the default start symbol for this test
    mock_grammar_instance._start_nonterminal = 'default_start'
    
    with pytest.raises(NotImplementedError, match="This is currently not implemented"):
        # We provide a start symbol that is not 'file_input'
        mock_grammar_instance.parse(start_symbol='some_other_symbol', error_recovery=True)

def test_parse_behavior_when_error_recovery_is_false(mock_grammar_instance):
    """
    In a real scenario, setting error_recovery=False should cause the underlying
    parser to raise a ParseError. Since we are mocking the parser, we
    assert the flag is passed correctly.
    """
    # We rely on the mock parser implementation to handle this,
    # but we verify the input to the parser object.
    mock_grammar_instance._parser.reset_mock()
    mock_grammar_instance.parse(error_recovery=False)
    
    # Check that the parser was initialized with error_recovery=False
    assert mock_grammar_instance._parser.call_args[1]['error_recovery'] is False

# --- Caching and Diffing Tests (High-level integration checks) ---

# NOTE: To properly test caching, we rely on the fixture setup which allows
# us to simulate the environment of the existing tests.

@patch('parso.file_io.load_module')
@patch('parso.file_io.try_to_save_module')
def test_parse_loads_from_cache(mock_try_to_save_module, mock_load_module, mock_grammar_instance, tmp_path):
    """
    Test that if cache is True and the module is found, the cached module is returned.
    """
    # 1. Setup the mock cache return value
    cached_node = MockNode()
    mock_load_module.return_value = cached_node

    # 2. Run parse
    result = mock_grammar_instance.parse(cache=True, path=tmp_path)

    # 3. Assertions
    # Check that the cache loading function was called
    mock_load_module.assert_called_once()
    # Check that parsing did NOT happen (i.e., try_to_save_module was not called)
    mock_try_to_save_module.assert_not_called()
    # Check that the result is the cached node
    assert result is cached_node

@patch('parso.file_io.load_module')
@patch('parso.file_io.try_to_save_module')
def test_parse_saves_and_returns_new_module_if_cache_miss(mock_try_to_save_module, mock_load_module, mock_grammar_instance, tmp_path):
    """
    Test that if cache is True and the module is NOT found (None), parsing proceeds and saving happens.
    """
    # 1. Setup the mock cache return value (cache miss)
    mock_load_module.return_value = None

    # 2. Run parse
    # We mock the parser to return a unique result node
    mock_grammar_instance._parser.reset_mock()
    result = mock_grammar_instance.parse(cache=True, path=tmp_path)

    # 3. Assertions
    # Check that the cache loading function was called
    mock_load_module.assert_called_once()
    # Check that the parsing happened (mock_grammar_instance._parser was called)
    assert mock_grammar_instance._parser.call_count == 1
    # Check that the saving function was called
    mock_try_to_save_module.assert_called_once()
    assert isinstance(result, MockNode)

@patch('parso.file_io.load_module')
@patch('parso.file_io.try_to_save_module')
def test_diff_cache_full_match(mock_try_to_save_module, mock_load_module, mock_grammar_instance, tmp_path):
    """
    Test that if diff_cache is True and the lines match, the cached node is returned
    and no re-parsing occurs.
    """
    # 1. Setup a mock cache item structure that includes lines
    class MockCacheItem:
        def __init__(self, node, lines):
            self.node = node
            self.lines = lines

    cached_node = MockNode()
    mock_cache_item = MockCacheItem(cached_node, ['line1', 'line2'])
    
    # We must patch the global `parser_cache` dictionary access behavior
    with patch('parso.file_io.parser_cache', {'hash': {tmp_path: mock_cache_item}}):
        # 2. Run parse
        result = mock_grammar_instance.parse(diff_cache=True, path=tmp_path)

    # 3. Assertions
    # Check that the parser was NOT called
    assert mock_grammar_instance._parser.call_count == 0
    # Check that the cached node was returned
    assert result is cached_node
    # Check that no saving happened
    mock_try_to_save_module.assert_not_called()

@patch('parso.file_io.load_module')
@patch('parso.file_io.try_to_save_module')
def test_diff_cache_lines_mismatch_triggers_reparse(mock_try_to_save_module, mock_load_module, mock_grammar_instance, tmp_path):
    """
    Test that if diff_cache is True and the lines have changed, re-parsing occurs
    and the new result is saved.
    """
    # 1. Setup a mock cache item structure that includes lines
    class MockCacheItem:
        def __init__(self, node, lines):
            self.node = node
            self.lines = lines

    old_lines = ['old line 1', 'old line 2']
    new_lines = ['new line 1', 'new line 2']
    
    cached_node = MockNode()
    mock_cache_item = MockCacheItem(cached_node, old_lines)

    # We must patch the global `parser_cache` dictionary access behavior
    with patch('parso.file_io.parser_cache', {'hash': {tmp_path: mock_cache_item}}):
        # 2. Run parse
        # Note: The internal mechanism for `diff_cache` relies on the input `lines`
        # being available. We assume the code path successfully reads `new_lines`.
        # Since we cannot mock `split_lines` easily, we assume the input is read successfully.
        
        # We need to mock the input lines to be new_lines for the internal check
        with patch('parso.grammar.split_lines', return_value=new_lines):
            result = mock_grammar_instance.parse(diff_cache=True, path=tmp_path)


    # 3. Assertions
    # Check that the parser was called (re-parse occurred)
    assert mock_grammar_instance._parser.call_count == 1
    # Check that the new result was saved
    mock_try_to_save_module.assert_called_once()
    assert isinstance(result, MockNode)
