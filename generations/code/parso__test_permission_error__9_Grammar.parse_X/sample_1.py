import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path
from typing import Union, Any
import hashlib

# Assume these imports are available from the parso environment
from parso.grammar import Grammar
from parso.file_io import FileIO, KnownContentFileIO
from parso.parser import BaseParser # Placeholder for parser type
from parso.tree import NodeOrLeaf # Placeholder for node type
from parso import python_bytes_to_unicode, split_lines

# --- Fixtures and Setup ---

@pytest.fixture
def mock_grammar():
    """Provides a mock Grammar instance."""
    grammar = Grammar(
        text="grammar_text",
        tokenizer=MagicMock(),
        parser=MagicMock(spec=BaseParser)
    )
    grammar._start_nonterminal = "Module"
    grammar._pgen_grammar = MagicMock()
    grammar._tokenizer = MagicMock()
    grammar._parser = MagicMock()
    return grammar

@pytest.fixture
def mock_file_io():
    """Provides a mock FileIO instance."""
    mock_io = MagicMock(spec=FileIO)
    mock_io.path = Path("test/file.py")
    mock_io.read.return_value = b"def hello(): pass"
    return mock_io

@pytest.fixture
def mock_code_content():
    """Provides mock content for testing."""
    return b"print('hello world')"

# --- Tests ---

def test_parse_requires_input(mock_grammar):
    """Tests that parsing requires either code, path, or file_io."""
    mock_grammar._tokenizer = MagicMock()
    mock_grammar._parser = MagicMock()

    with pytest.raises(TypeError) as e:
        mock_grammar.parse(code=None, path=None, file_io=None)
    assert "Please provide either code or a path." in str(e.value)

def test_parse_path_handling(mock_grammar):
    """Tests path normalization."""
    mock_grammar._tokenizer = MagicMock()
    mock_grammar._parser = MagicMock()
    
    # Mock Path conversion for testing
    with patch('parso.grammar.Path', side_effect=lambda p: Path(p)):
        mock_grammar.parse(path="/some/file.py")

def test_parse_with_code_and_known_content_file_io(mock_grammar, mock_code_content):
    """Tests standard parsing when code is provided."""
    mock_grammar._tokenizer = MagicMock()
    mock_grammar._parser = MagicMock()

    # Mock KnownContentFileIO creation
    with patch('parso.grammar.KnownContentFileIO', return_value=MagicMock(spec=KnownContentFileIO)) as MockKCFIO:
        # Mock the content reading for the KnownContentFileIO instance
        mock_kcfio_instance = MockKCFIO.return_value
        mock_kcfio_instance.path = Path("in_memory_code")
        
        # Mock the decoding process
        with patch('parso.grammar.python_bytes_to_unicode', return_value="print('hello world')") as mock_decode:
            # Mock the tokenizer and parser outputs
            mock_grammar._tokenizer.return_value = ["token1"]
            mock_grammar._parser.return_value = MagicMock()
            mock_grammar._parser.return_value.parse.return_value = MagicMock(name="RootNode")

            result = mock_grammar.parse(code=mock_code_content)

            assert result == mock_grammar._parser.return_value.parse.return_value
            mock_decode.assert_called_once()
            MockKCFIO.assert_called_once_with(Path("in_memory_code"), mock_code_content)

def test_parse_with_file_io_path(mock_grammar, mock_file_io):
    """Tests standard parsing when path and FileIO are provided."""
    mock_grammar._tokenizer = MagicMock()
    mock_grammar._parser = MagicMock()

    # Mock FileIO usage when code is None
    with patch('parso.grammar.FileIO', return_value=mock_file_io) as MockFileIO:
        mock_file_io.read.return_value = b"file content"

        mock_grammar._tokenizer.return_value = ["token1"]
        mock_grammar._parser.return_value = MagicMock()
        mock_grammar._parser.return_value.parse.return_value = MagicMock(name="RootNode")

        result = mock_grammar.parse(path="file.py")

        mock_file_io.read.assert_called_once()
        assert result == mock_grammar._parser.return_value.parse.return_value
        MockFileIO.assert_called_once_with(Path("file.py"))

def test_parse_start_symbol_default(mock_grammar):
    """Tests that the start symbol defaults correctly."""
    mock_grammar._tokenizer = MagicMock()
    mock_grammar._parser = MagicMock()

    result = mock_grammar.parse(code="code")
    
    # The parser should be called with the default start nonterminal
    mock_grammar._parser.assert_called_once()
    args, kwargs = mock_grammar._parser.call_args
    assert kwargs['start_nonterminal'] == "Module"

def test_parse_start_symbol_override(mock_grammar):
    """Tests that the start symbol can be explicitly overridden."""
    mock_grammar._tokenizer = MagicMock()
    mock_grammar._parser = MagicMock()

    mock_grammar.parse(code="code", start_symbol="CustomRule")
    
    # The parser should be called with the custom start nonterminal
    mock_grammar._parser.assert_called_once()
    args, kwargs = mock_grammar._parser.call_args
    assert kwargs['start_nonterminal'] == "CustomRule"

def test_parse_error_recovery_not_implemented(mock_grammar):
    """Tests the NotImplementedError path when error_recovery=True and start_symbol != 'file_input'."""
    mock_grammar._tokenizer = MagicMock()
    mock_grammar._parser = MagicMock()

    with pytest.raises(NotImplementedError) as e:
        mock_grammar.parse(code="code", error_recovery=True)
    assert "currently not implemented" in str(e.value)

# --- Caching Tests ---

@patch('parso.grammar.load_module')
def test_parse_loads_from_cache_if_available(mock_load_module, mock_grammar, mock_file_io):
    """Tests that parsing returns the cached module if found."""
    mock_load_module.return_value = MagicMock(name="CachedModule")
    
    result = mock_grammar.parse(cache=True, file_io=mock_file_io)
    
    mock_load_module.assert_called_once()
    assert result == mock_load_module.return_value

@patch('parso.grammar.load_module')
def test_parse_skips_cache_load_if_not_found(mock_load_module, mock_grammar, mock_file_io):
    """Tests that parsing proceeds normally if cache load returns None."""
    mock_load_module.return_value = None
    
    # Setup standard parsing mocks
    mock_grammar._tokenizer = MagicMock()
    mock_grammar._parser = MagicMock()
    mock_grammar._parser.return_value.parse.return_value = MagicMock(name="RootNode")

    result = mock_grammar.parse(cache=True, file_io=mock_file_io)
    
    mock_load_module.assert_called_once()
    assert result.name == "RootNode"

@patch('parso.grammar.try_to_save_module')
def test_parse_saves_cache_on_success(mock_try_to_save_module, mock_grammar, mock_file_io):
    """Tests that try_to_save_module is called when caching is enabled and parsing succeeds."""
    mock_grammar._tokenizer = MagicMock()
    mock_grammar._parser = MagicMock()
    root_node = MagicMock(name="RootNode")
    
    mock_grammar._parser.return_value.parse.return_value = root_node

    mock_grammar.parse(cache=True, file_io=mock_file_io)

    mock_try_to_save_module.assert_called_once()
    # Check that the correct root_node was passed
    args, _ = mock_try_to_save_module.call_args
    assert args[2] is root_node

@patch('parso.grammar.try_to_save_module')
def test_parse_does_not_save_cache_if_caching_disabled(mock_try_to_save_module, mock_grammar, mock_file_io):
    """Tests that try_to_save_module is not called when caching is disabled."""
    mock_grammar._tokenizer = MagicMock()
    mock_grammar._parser = MagicMock()
    root_node = MagicMock(name="RootNode")
    
    mock_grammar._parser.return_value.parse.return_value = root_node

    mock_grammar.parse(cache=False, file_io=mock_file_io)

    mock_try_to_save_module.assert_not_called()

# --- Diff Caching Tests ---

@patch('parso.grammar.try_to_save_module')
@patch('parso.grammar.parser_cache', new={}) # Ensure parser_cache starts clean
def test_parse_diff_cache_hit_same_lines(mock_try_to_save_module, mock_grammar, mock_file_io):
    """Tests that if lines are unchanged, the cached node is returned immediately."""
    
    old_lines = ["line1\n", "line2\n"]
    module_node = MagicMock(name="CachedModule")
    
    # Simulate cache item structure
    mock_cache_item = MagicMock()
    mock_cache_item.node = module_node
    mock_cache_item.lines = old_lines
    
    # Populate parser_cache
    mock_grammar._hashed = "some_hash"
    parser_cache[mock_grammar._hashed] = {mock_file_io.path: mock_cache_item}
    
    # Mock the diff parser
    mock_diff_parser = MagicMock()
    mock_grammar._diff_parser = mock_diff_parser
    
    # Mock the standard parsing path to ensure it's skipped
    mock_grammar._tokenizer = MagicMock()
    mock_grammar._parser = MagicMock()

    lines = old_lines # Lines are identical
    
    result = mock_grammar.parse(diff_cache=True, file_io=mock_file_io)
    
    # Should return the cached node and skip parsing
    assert result == module_node
    mock_grammar._tokenizer.assert_not_called()
    mock_grammar._parser.assert_not_called()
    mock_try_to_save_module.assert_not_called()

@patch('parso.grammar.try_to_save_module')
@patch('parso.grammar.parser_cache', new={}) # Ensure parser_cache starts clean
def test_parse_diff_cache_miss_and_update(mock_try_to_save_module, mock_grammar, mock_file_io):
    """Tests that if lines change, parsing occurs, diffing happens, and cache is updated."""
    
    old_lines = ["line1\n", "line2\n"]
    new_lines = ["line1\n", "line3\n"]
    
    # Simulate cache item structure
    mock_cache_item = MagicMock()
    mock_cache_item.node = MagicMock(name="OldModule")
    mock_cache_item.lines = old_lines
    
    mock_grammar._hashed = "some_hash"
    parser_cache[mock_grammar._hashed] = {mock_file_io.path: mock_cache_item}
    
    # Mock the diff parser
    mock_diff_parser = MagicMock()
    mock_grammar._diff_parser = mock_diff_parser
    
    # Mock the parser result (the original module node)
    old_module_node = mock_cache_item.node
    
    # Mock the parsing and diffing flow
    mock_grammar._tokenizer = MagicMock()
    mock_grammar._parser = MagicMock()
    
    # The diff parser returns the newly updated node
    new_node = MagicMock(name="NewModule")
    mock_diff_parser.return_value = new_node
    
    # Mock the return value of the full standard parser (which is ignored in this flow)
    mock_grammar._parser.return_value.parse.return_value = old_module_node

    result = mock_grammar.parse(diff_cache=True, file_io=mock_file_io)
    
    # 1. Ensure the diff parser was called
    mock_diff_parser.assert_called_once()
    
    # 2. Ensure the new node was returned
    assert result == new_node
    
    # 3. Ensure the result was saved
    mock_try_to_save_module.assert_called_once()

def test_parse_diff_cache_missing_key(mock_grammar, mock_file_io):
    """Tests that if the path is missing from parser_cache, standard parsing proceeds."""
    
    # Ensure parser_cache is effectively empty for this test
    mock_grammar._hashed = "some_hash"
    parser_cache[mock_grammar._hashed] = {} # Empty cache for this path
    
    mock_grammar._diff_parser = MagicMock()
    mock_grammar._tokenizer = MagicMock()
    mock_grammar._parser = MagicMock()
    root_node = MagicMock(name="RootNode")
    mock_grammar._parser.return_value.parse.return_value = root_node
    
    result = mock_grammar.parse(diff_cache=True, file_io=mock_file_io)
    
    # Since the key was missing, it should fall back to standard parsing and caching
    assert result == root_node
    # Verify that try_to_save_module is called, as we just performed the first parse
    mock_grammar._tokenizer.assert_called_once()

# --- Decoding and IO Tests ---

@patch('parso.grammar.python_bytes_to_unicode', side_effect=UnicodeDecodeError("utf-8", b'bad',
