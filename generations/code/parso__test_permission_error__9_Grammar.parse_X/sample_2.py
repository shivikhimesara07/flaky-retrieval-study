import pytest
import os
from pathlib import Path
from unittest.mock import MagicMock, patch
from typing import Any, Dict, List, Union

# Assuming core parso components are available for testing context
# Since we are testing the public interface, we mock internal dependencies.
from parso.grammar import Grammar
from parso.tree import NodeOrLeaf
from parso.parser import BaseParser
from parso.file_io import FileIO, KnownContentFileIO
from parso.util import python_bytes_to_unicode, split_lines
from parso.cache import load_module, try_to_save_module, parser_cache

# Mock dependencies needed for the Grammar class setup
# In a real test environment, these would come from parso internals.
class MockGrammar(Grammar):
    def __init__(self, text: str, *, tokenizer=None, parser=BaseParser):
        # Minimal mock setup for testing parse()
        self._pgen_grammar = MagicMock()
        self._parser = parser
        self._tokenizer = tokenizer if tokenizer is not None else MagicMock()
        self._diff_parser = None # Initialize for testing diff_cache
        self._start_nonterminal = 'module'
        self._hashed = "hashed_code"

# Fixtures
@pytest.fixture
def grammar():
    """Provides a basic Grammar instance for testing."""
    # We use MockGrammar to avoid actual dependency on generate_grammar
    return MockGrammar("some code")

@pytest.fixture
def mock_parser_result():
    """Mock object representing the result of the parser."""
    mock_p = MagicMock()
    mock_p.parse.return_value = MagicMock(spec=NodeOrLeaf)
    return mock_p

@pytest.fixture
def mock_tokenizer():
    """Mock object representing the tokenizer."""
    return MagicMock()

@patch('parso.grammar.generate_grammar', return_value=MagicMock())
def test_grammar_init(mock_generate_grammar):
    """Tests that the grammar initializes correctly."""
    g = Grammar("test code")
    assert g._pgen_grammar is not None
    assert g._hashed == "30d12d139841881523ce9126f96586b18c9629c79f9e96a933b506522b6e0f8e"

# --- Test Basic Parsing ---

@patch('parso.grammar.KnownContentFileIO')
@patch('parso.grammar.python_bytes_to_unicode', return_value="print('test')")
def test_parse_basic_string_input(mock_to_unicode, MockKnownContentFileIO, grammar, mock_tokenizer, mock_parser_result):
    """Tests successful parsing when code is provided as a string."""
    
    # Mock FileIO instantiation (since we skip file usage here)
    MockKnownContentFileIO.return_value = MagicMock(spec=KnownContentFileIO)
    
    grammar._tokenizer = mock_tokenizer
    grammar._parser = mock_parser_result
    
    # Setup expected behavior
    mock_tokenizer.return_value = ["line1", "line2"]
    
    result = grammar.parse("def f(): pass")
    
    # Assertions
    mock_tokenizer.assert_called_once()
    mock_parser_result.assert_called_once()
    assert result == mock_parser_result.parse.return_value

@patch('parso.grammar.FileIO')
@patch('parso.grammar.python_bytes_to_unicode', return_value="print('test')")
def test_parse_basic_file_input_no_cache(mock_to_unicode, MockFileIO, grammar, mock_tokenizer, mock_parser_result):
    """Tests successful parsing when path is provided (no caching)."""
    
    mock_file_io_instance = MagicMock(spec=FileIO)
    mock_file_io_instance.read.return_value = b"some bytes"
    MockFileIO.return_value = mock_file_io_instance
    
    grammar._tokenizer = mock_tokenizer
    grammar._parser = mock_parser_result
    
    # Call with path
    result = grammar.parse(path="/fake/path.py")
    
    # Assertions
    MockFileIO.assert_called_once_with("/fake/path.py")
    mock_file_io_instance.read.assert_called_once()
    mock_tokenizer.assert_called_once()
    assert result == mock_parser_result.parse.return_value

# --- Test Error Handling and Input Validation ---

def test_parse_no_input_raises_type_error(grammar):
    """Tests that parsing fails if neither code, path, nor file_io is provided."""
    with pytest.raises(TypeError) as excinfo:
        grammar.parse(code=None, path=None, file_io=None)
    assert "Please provide either code or a path." in str(excinfo.value)

def test_parse_start_symbol_enforced_when_error_recovery_false(grammar, mock_parser_result):
    """Tests that if error_recovery=False, start_symbol must be provided or use default."""
    grammar._start_nonterminal = 'custom_symbol'

    # Case 1: Explicitly setting start_symbol
    result = grammar.parse(start_symbol='custom_symbol')
    mock_parser_result.assert_called_once_with(
        grammar._pgen_grammar,
        error_recovery=False,
        start_nonterminal='custom_symbol'
    )
    
    # Reset mock calls
    mock_parser_result.reset_mock()

    # Case 2: Relying on default
    result = grammar.parse(error_recovery=False)
    mock_parser_result.assert_called_once_with(
        grammar._pgen_grammar,
        error_recovery=False,
        start_nonterminal='custom_symbol'
    )


def test_parse_not_implemented_error(grammar):
    """
    Tests the NotImplementedError when error_recovery=True and start_symbol != 'file_input'.
    """
    # Ensure the default start_symbol is not 'file_input'
    grammar._start_nonterminal = 'module' 
    
    with pytest.raises(NotImplementedError) as excinfo:
        grammar.parse(error_recovery=True, start_symbol='module')
    
    assert "This is currently not implemented." in str(excinfo.value)

# --- Test Caching Logic ---

@patch('parso.grammar.load_module', side_effect=[MagicMock(spec=NodeOrLeaf)])
@patch('parso.grammar.KnownContentFileIO')
@patch('parso.grammar.python_bytes_to_unicode', return_value="code")
def test_parse_cache_hit(mock_to_unicode, MockKnownContentFileIO, mock_load_module, grammar, mock_tokenizer):
    """Tests that if caching is enabled and the module is found, it returns the cached result."""
    
    mock_file_io_instance = MagicMock()
    mock_file_io_instance.path = Path("/cache/path")
    MockKnownContentFileIO.return_value = mock_file_io_instance
    
    grammar.parse(
        code="code", 
        cache=True, 
        path="/cache/path" # Path required for cache detection
    )
    
    # Check if load_module was called
    mock_load_module.assert_called_once()
    
    # Check that parsing logic was skipped
    mock_tokenizer.assert_not_called()

@patch('parso.grammar.load_module', return_value=None)
@patch('parso.grammar.KnownContentFileIO')
@patch('parso.grammar.python_bytes_to_unicode', return_value="code")
def test_parse_cache_miss_performs_parsing(mock_to_unicode, MockKnownContentFileIO, mock_load_module, grammar, mock_tokenizer, mock_parser_result):
    """Tests that if caching is enabled but the module is not found, parsing occurs and saving is triggered."""
    
    mock_file_io_instance = MagicMock()
    mock_file_io_instance.path = Path("/cache/path")
    MockKnownContentFileIO.return_value = mock_file_io_instance
    
    # Setup mocks for parsing
    grammar._tokenizer = mock_tokenizer
    grammar._parser = mock_parser_result
    
    # Mock try_to_save_module to check if it was called
    with patch('parso.grammar.try_to_save_module') as mock_save:
        grammar.parse(
            code="code", 
            cache=True, 
            path="/cache/path"
        )
        
        # Assertions
        mock_load_module.assert_called_once() # Cache check happened
        mock_tokenizer.assert_called_once() # Parsing occurred
        mock_save.assert_called_once() # Saving occurred

# --- Test Diff Caching Logic ---

@patch('parso.grammar.try_to_save_module')
@patch('parso.grammar.load_module', return_value=None)
@patch('parso.grammar.KnownContentFileIO')
@patch('parso.grammar.python_bytes_to_unicode', return_value="new code")
def test_parse_diff_cache_hit(mock_to_unicode, MockKnownContentFileIO, mock_load_module, mock_save, grammar, mock_tokenizer, mock_parser_result):
    """Tests diff cache hit: old lines match new lines, returns cached node."""
    
    # Setup initial state
    mock_old_lines = ["old line 1", "old line 2"]
    mock_cached_node = MagicMock(spec=NodeOrLeaf)
    
    mock_module_cache_item = MagicMock()
    mock_module_cache_item.node = mock_cached_node
    mock_module_cache_item.lines = mock_old_lines
    
    # Mock parser_cache access
    global parser_cache
    parser_cache = {}
    parser_cache[grammar._hashed] = {
        "/fake/path": mock_module_cache_item
    }
    
    mock_file_io_instance = MagicMock()
    mock_file_io_instance.path = Path("/fake/path")
    MockKnownContentFileIO.return_value = mock_file_io_instance
    
    grammar._diff_parser = MagicMock()
    
    # Call with diff cache enabled
    result = grammar.parse(
        code="new code", 
        diff_cache=True, 
        path="/fake/path"
    )
    
    # Assertions
    assert result == mock_cached_node
    # No parsing should happen
    mock_tokenizer.assert_not_called()
    # No saving should happen
    mock_save.assert_not_called()


@patch('parso.grammar.try_to_save_module')
@patch('parso.grammar.load_module', return_value=None)
@patch('parso.grammar.KnownContentFileIO')
@patch('parso.grammar.python_bytes_to_unicode', return_value="new code")
def test_parse_diff_cache_miss_and_update(mock_to_unicode, MockKnownContentFileIO, mock_load_module, mock_save, grammar, mock_tokenizer, mock_parser_result):
    """Tests diff cache miss: parsing occurs, diff parser updates, and results are saved."""
    
    # Setup initial state (cache miss)
    global parser_cache
    parser_cache = {}
    
    mock_file_io_instance = MagicMock()
    mock_file_io_instance.path = Path("/fake/path")
    MockKnownContentFileIO.return_value = mock_file_io_instance

    grammar._diff_parser = MagicMock()
    
    # Setup mocking for the successful parse outcome
    mock_parsed_node = MagicMock(spec=NodeOrLeaf)
    mock_parser_result.parse.return_value = mock_parsed_node
    
    mock_tokenizer = MagicMock()
    mock_tokenizer.return_value = ["new line 1", "new line 2"]
    grammar._tokenizer = mock_tokenizer
    grammar._parser = mock_parser_result

    # Call with diff cache enabled
    grammar.parse(
        code="new code", 
        diff_cache=True, 
        path="/fake/path"
    )
    
    # Assertions
    # 1. Parsing occurred
    mock_tokenizer.assert_called_once()
    
    # 2. Diff parser was called using the old cached module
    mock_diff_parser = grammar._diff_parser
    mock_diff_parser.assert_called_once()
    
    # 3. Saving occurred
    mock_save.assert_called_once()

# --- Test I/O and Path Handling ---

@patch('parso.grammar.FileIO')
def test_parse_path_converts_to_pathlib(mock_FileIO, grammar):
    """Tests internal conversion of string path to Path object."""
    
    path_str = "/test/path"
    
    # Calling parse triggers the Path conversion logic
    grammar.parse(path=path_str)
    
    # Check if the variable was internally converted (by checking if FileIO was instantiated correctly)
    mock_FileIO.assert_called_once_with(path_str)

@patch('parso.grammar.FileIO')
def test_parse_path_accepts_pathlib(mock_FileIO, grammar):
    """Tests internal handling when path is already a Path object."""
    
    path_obj = Path("/test/path")
    
    # Calling parse triggers the Path conversion logic (which should pass through)
    grammar.parse(path=path_obj)
    
    # Check if FileIO was instantiated correctly
    mock_FileIO.assert_called_once_with(path_obj)
