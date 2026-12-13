import os
import pytest
import tempfile
from pathlib import Path
from unittest.mock import Mock, MagicMock, patch, call
from typing import Union
from parso.grammar import Grammar
from parso.cache import _NodeCacheItem
from parso import file_io
from parso._compatibility import is_pypy

# --- Fixtures and Helper Setup ---

@pytest.fixture
def mock_grammar():
    """Fixture to provide a mock Grammar instance."""
    # We need a mock grammar that has minimal internal state to function
    mock_g = Mock(spec=Grammar)
    mock_g._start_nonterminal = 'module'
    mock_g._pgen_grammar = Mock()
    mock_g._tokenizer = Mock()
    mock_g._parser = Mock()
    return mock_g

@pytest.fixture
def mock_node_data():
    """Provides mock nodes for testing."""
    node_a = Mock()
    node_b = Mock()
    return node_a, node_b

@pytest.fixture
def mock_file_io(tmp_path):
    """Fixture for a known content file I/O object."""
    mock_io = Mock(spec=file_io.KnownContentFileIO)
    mock_io.path = Path(tmp_path / 'test_file.py')
    return mock_io

def setup_grammar_instance(mock_grammar, mock_node_data):
    """Sets up a basic working grammar state."""
    node_a, node_b = mock_node_data
    
    # Ensure the parser mock returns a callable object
    mock_parser = mock_grammar._parser
    mock_parser.return_value.parse.return_value = node_a
    
    # Ensure the grammar mock has a known start symbol
    mock_grammar._start_nonterminal = 'module'
    
    return mock_grammar, node_a, node_b

# --- Test Cases ---

def test_parse_requires_input(mock_grammar):
    """Test that parse raises TypeError if no code, path, or file_io is provided."""
    
    # Test 1: None, None, None
    with pytest.raises(TypeError, match="Please provide either code or a path."):
        mock_grammar.parse(code=None, path=None, file_io=None)

def test_parse_handles_path_conversion(mock_grammar, tmp_path):
    """Test that string paths are correctly converted to Path objects."""
    
    # Setup a dummy file IO
    io = file_io.KnownContentFileIO(path=str(tmp_path / 'test.py'), code='print(1)')
    
    # We rely on the internal logic to check the type, so we ensure the path is used correctly
    # This test primarily checks that the internal conversion logic executes without failure
    
    # We mock the internal logic that uses path (e.g., caching) to avoid full system dependency
    with patch('parso.grammar.load_module', return_value=None):
        mock_grammar.parse(path=str(tmp_path / 'test.py'))
    
    # Assert that the internal state (which relies on path conversion) proceeds
    assert mock_grammar._hashed is not None # Minimal check to ensure initialization happened

def test_parse_start_symbol_default(mock_grammar):
    """Test that if start_symbol is None, it uses the internal default."""
    
    # Ensure the internal default is set
    mock_grammar._start_nonterminal = 'test_start'
    
    result = mock_grammar.parse(code='code')
    
    # Check that the parser was called with the correct start nonterminal
    mock_grammar._parser.return_value.parse.assert_called_once()
    args, _ = mock_grammar._parser.return_value.parse.call_args
    assert args[1] == 'test_start'

def test_parse_start_symbol_override(mock_grammar):
    """Test that an explicitly provided start_symbol is used."""
    
    mock_grammar._start_nonterminal = 'default_start'
    
    mock_grammar.parse(code='code', start_symbol='custom_start')
    
    # Check that the parser was called with the custom symbol
    mock_grammar._parser.return_value.parse.assert_called_once()
    args, _ = mock_grammar._parser.return_value.parse.call_args
    assert args[1] == 'custom_start'

@pytest.mark.parametrize("error_recovery", [True, False])
def test_parse_error_recovery_policy(mock_grammar, error_recovery):
    """
    Test the NotImplementedError check when error_recovery is True and start_symbol is not 'file_input'.
    """
    mock_grammar._start_nonterminal = 'default'
    
    if error_recovery:
        # This specific check in the source code raises NotImplementedError
        with pytest.raises(NotImplementedError, match="This is currently not implemented."):
            mock_grammar.parse(code='code', error_recovery=True)
    else:
        # If False, it should proceed normally
        try:
            mock_grammar.parse(code='code', error_recovery=False)
        except NotImplementedError:
            pytest.fail("Parse should have succeeded when error_recovery=False")

@patch('parso.grammar.KnownContentFileIO')
@patch('parso.grammar.python_bytes_to_unicode', side_effect=lambda x: x)
def test_parse_reads_code_from_file_io(mock_unicode, MockFileIO):
    """Test that if code is None, the content is read from file_io."""
    
    mock_grammar = Mock()
    mock_grammar._parser = Mock()
    
    test_code = "x = 1"
    
    # Setup file_io to return content
    mock_io = MockFileIO.return_value
    mock_io.read.return_value = test_code.encode()
    
    # We must mock the tokenization and parsing steps to ensure the read happens before they are called
    with patch('parso.grammar.split_lines') as mock_split_lines, \
         patch('parso.grammar.KnownContentFileIO') as MockKnownContentFileIO:
        
        # Call parse with only path (code is None)
        mock_grammar.parse(path=None, file_io=mock_io)
        
        # Assert read was called
        mock_io.read.assert_called_once()
        
        # Assert the subsequent steps were executed
        mock_split_lines.assert_called_once()


@patch('parso.grammar.load_module')
def test_parse_cache_hit(mock_load_module, mock_grammar, mock_node_data):
    """Test that parsing is skipped if a valid module is found in the cache."""
    mock_node_a, _ = mock_node_data
    
    # Simulate cache hit
    mock_load_module.return_value = mock_node_a
    
    # Run parse
    result = mock_grammar.parse(code='some code', cache=True)
    
    # Assert that the result is the cached node
    assert result is mock_node_a
    
    # Assert that the parser was never called
    mock_grammar._parser.assert_not_called()

@patch('parso.grammar.load_module', return_value=None)
@patch('parso.grammar.try_to_save_module')
def test_parse_cache_miss_and_rebuild(mock_try_save, mock_load_module, mock_grammar, mock_node_data):
    """Test that parsing occurs when cache is missed, and the result is saved."""
    
    _, mock_node_a = mock_node_data
    
    # Setup mock parser to return node_a
    mock_grammar._parser.return_value.parse.return_value = mock_node_a
    
    # Run parse
    result = mock_grammar.parse(code='new code', cache=True)
    
    # Assert the parsing process ran
    mock_grammar._parser.assert_called_once()
    
    # Assert the result is the newly parsed node
    assert result is mock_node_a
    
    # Assert that the saving mechanism was triggered
    mock_try_save.assert_called_once()

@patch('parso.grammar.parser_cache', {
    'hash1': {Path('file_a.py'): _NodeCacheItem('node_a', ['line1'])}
})
@patch('parso.grammar.split_lines')
def test_parse_diff_cache_hit(mock_split_lines, mock_grammar, mock_node_data):
    """Test that diff caching skips parsing if lines haven't changed."""
    
    # Setup the environment for a cache hit
    mock_node_a, _ = mock_node_data
    
    # Mock the cache item to contain the same lines
    cache_item = _NodeCacheItem('node_a', ['line1', 'line2'])
    
    # Mock the lines being passed to the function (must match the stored lines)
    lines = ['line1\n', 'line2\n']
    mock_split_lines.return_value = lines
    
    # Run parse (diff_cache=True)
    result = mock_grammar.parse(
        code='code', 
        diff_cache=True, 
        cache=False
    )
    
    # Assert the result is the cached node
    assert result is cache_item.node
    
    # Assert that the parser was never called
    mock_grammar._parser.assert_not_called()

@patch('parso.grammar.parser_cache', {
    'hash1': {Path('file_b.py'): _NodeCacheItem('node_a', ['old_line1'])}
})
@patch('parso.grammar.split_lines')
@patch('parso.grammar.try_to_save_module')
@patch('parso.grammar.MockDiffParser') # Mock the diff parser class
def test_parse_diff_cache_miss_and_update(MockDiffParser, mock_try_save, mock_split_lines, mock_grammar, mock_node_data):
    """
    Test that when lines change, the diff parser is used, and the new node is saved.
    """
    
    # 1. Setup
    old_lines = ['old_line1\n']
    new_lines = ['new_line1\n', 'new_line2\n']
    
    # Get the initial cached node (which we are updating)
    initial_node = mock_node_data[0]
    
    # Mock the diff parser's behavior
    mock_diff_parser = MockDiffParser.return_value
    new_node = mock.Mock()
    
    # The diff parser is expected to return a node that needs updating
    mock_diff_parser.return_value.update.return_value = new_node
    
    # 2. Setup mock_split_lines to return the new lines
    mock_split_lines.return_value = new_lines
    
    # 3. Run parse
    result = mock_grammar.parse(
        code='code', 
        diff_cache=True, 
        cache=False, 
        diff_cache=True
    )
    
    # 4. Assertions
    
    # The parser was NOT called (the diff mechanism handled it)
    mock_grammar._parser.assert_not_called()
    
    # The diff parser was called
    mock_diff_parser.assert_called_once()
    
    # The resulting node is the one produced by the diff parser
    assert result is new_node
    
    # The saving mechanism was triggered
    mock_try_save.assert_called_once()

def test_parse_diff_cache_requires_diff_parser(mock_grammar):
    """Test that diff_cache raises TypeError if _diff_parser is None."""
    mock_grammar._diff_parser = None
    
    with pytest.raises(TypeError, match="You have to define a diff parser"):
        mock_grammar.parse(
            code='code', 
            diff_cache=True
        )
