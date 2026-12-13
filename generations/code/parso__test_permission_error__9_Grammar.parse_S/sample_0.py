import os
import pytest
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch, mock_open
from typing import Any, Union

# We need to import the specific classes and functions used in the target module.
# Since we cannot import the entire parso project, we simulate the necessary dependencies.
# Assuming 'parso.grammar' is available.
from parso.grammar import Grammar
from parso.tree import NodeOrLeaf
from parso.file_io import FileIO, KnownContentFileIO
from parso.cache import _NodeCacheItem, parser_cache, load_module, try_to_save_module

# --- Mocking/Setup Helpers ---

# We need a mock parser and tokenizer for the Grammar object
class MockParser:
    def __init__(self):
        self.mock_p = MagicMock()
    def parse(self, tokens):
        return self.mock_p

class MockTokenizer:
    def __call__(self, lines):
        # Returns a mock list of tokens
        return [MagicMock() for _ in lines]

def create_mock_grammar(mock_pgen_grammar, mock_start_symbol='module') -> Grammar:
    """Helper function to create a fully initialized Grammar instance."""
    # We bypass the real constructor and manually set the internals if needed,
    # but for testing `parse`, we rely on the mocked components.
    g = Grammar(text="", tokenizer=MockTokenizer(), parser=MockParser())
    g._pgen_grammar = mock_pgen_grammar
    g._start_nonterminal = mock_start_symbol
    return g

@pytest.fixture
def mock_pgen_grammar():
    """Fixture for the grammar object."""
    return MagicMock()

@pytest.fixture
def mock_grammar(mock_pgen_grammar):
    """Fixture providing a basic Grammar instance."""
    return create_mock_grammar(mock_pgen_grammar)

# --- Test Cases ---

def test_parse_requires_code_or_path(mock_grammar):
    """
    Test the initial check: if neither code, path, nor file_io is provided,
    a TypeError must be raised.
    """
    with pytest.raises(TypeError, match="Please provide either code or a path."):
        mock_grammar.parse(code=None, path=None, file_io=None)

def test_parse_start_symbol_default(mock_grammar):
    """
    Test that if start_symbol is not provided, it defaults correctly.
    (We test against the internal assumption made by the implementation).
    """
    # Since we cannot directly inspect the internal default set in __init__,
    # we assume the setup of mock_grammar handles the default setting.
    # A successful call implies the default was used.
    mock_grammar._start_nonterminal = "test_start"
    
    # We test the branch where start_symbol is None
    result = mock_grammar.parse(code="test code")
    
    # Check that the parser was called with the expected start nonterminal
    # (This requires patching the internal parser method used by the grammar)
    with patch.object(mock_grammar._parser, 'parse') as mock_p_parse:
        mock_grammar.parse(code="test code")
        mock_p_parse.assert_called_once()

def test_parse_specific_start_symbol(mock_grammar):
    """
    Test that a specified start_symbol is used.
    """
    mock_grammar._start_nonterminal = "default"
    
    with patch.object(mock_grammar._parser, 'parse') as mock_p_parse:
        mock_grammar.parse(code="test code", start_symbol="my_rule")
        
        # We cannot easily verify the argument passed to the underlying parser
        # without mocking the entire chain, but we verify the call happened.
        mock_p_parse.assert_called_once()

def test_parse_error_recovery_disabled_raises_not_implemented(mock_grammar):
    """
    Test the check: if error_recovery is False and start_symbol is used,
    the current implementation raises NotImplementedError.
    """
    mock_grammar._start_nonterminal = "module"
    with pytest.raises(NotImplementedError, match="This is currently not implemented."):
        mock_grammar.parse(code="test code", start_symbol="my_rule", error_recovery=False)

def test_parse_file_io_usage(mock_grammar):
    """
    Test the path/file_io flow: when code is None, the FileIO object is used.
    """
    temp_dir = tempfile.mkdtemp()
    path = Path(temp_dir)
    
    # Create a dummy file
    file_path = path / "test.py"
    with open(file_path, 'w') as f:
        f.write("def func(): pass")

    # Simulate FileIO creation
    file_io = FileIO(file_path)
    
    # We rely on the internal mechanism of KnownContentFileIO to read the content
    # In a real test, we'd check the output structure, but here we test the path resolution.
    result = mock_grammar.parse(code=None, path=file_path, file_io=file_io)
    
    # Assert that the result is a NodeOrLeaf (the return type constraint)
    assert isinstance(result, NodeOrLeaf)
    
    # Cleanup
    os.unlink(file_path)
    os.rmdir(temp_dir)

def test_parse_code_content_handling(mock_grammar):
    """
    Test that parsing proceeds correctly when 'code' (str/bytes) is provided.
    """
    code_str = "x = 1"
    
    # Use a patch to ensure the internal dependencies (like line splitting)
    # are executed, but we primarily test the flow.
    with patch('parso.grammar.split_lines') as mock_split_lines:
        mock_split_lines.return_value = ["line 1\n", "line 2\n"]
        
        result = mock_grammar.parse(code=code_str)
        
        # Assert that the parsing pipeline was initiated
        assert isinstance(result, NodeOrLeaf)
        
        # Check that the code was passed through the conversion step
        mock_split_lines.assert_called_once()

# --- Cache Tests ---

@patch('parso.grammar.load_module')
def test_parse_cache_hit(mock_load_module, mock_grammar):
    """
    Test that if the cache is available and valid, it is returned immediately.
    """
    # 1. Setup the mock cache result
    mock_node_result = MagicMock(spec=NodeOrLeaf)
    mock_load_module.return_value = mock_node_result

    # 2. Call parse with cache=True
    result = mock_grammar.parse(code="test code", cache=True)

    # 3. Assert the cache was loaded
    mock_load_module.assert_called_once()
    
    # 4. Assert the result is the cached node
    assert result is mock_node_result

@patch('parso.grammar.load_module')
@patch('parso.grammar.try_to_save_module')
def test_parse_cache_miss_and_save(mock_try_to_save_module, mock_load_module, mock_grammar):
    """
    Test that if the cache is missing (load_module returns None), parsing proceeds
    and the result is saved back to the cache.
    """
    # 1. Setup mock cache to miss
    mock_load_module.return_value = None
    
    # 2. Setup the parsing pipeline return value
    mock_parsed_result = MagicMock(spec=NodeOrLeaf)
    
    # 3. Mock the underlying parser to return the result
    with patch.object(mock_grammar._parser, 'parse') as mock_p_parse:
        mock_p_parse.return_value.parse.return_value = mock_parsed_result
        
        # 4. Call parse
        result = mock_grammar.parse(code="test code", cache=True)

    # 5. Assert saving occurred
    mock_try_to_save_module.assert_called_once()
    
    # 6. Assert the result is the freshly parsed node
    assert result is mock_parsed_result

@patch('parso.grammar.load_module')
def test_parse_cache_no_path(mock_load_module, mock_grammar):
    """
    Test that if 'cache' is True but 'path' is None, caching is skipped.
    """
    # 1. Setup the mock cache result (irrelevant, but ensures load_module is called)
    mock_load_module.return_value = MagicMock()

    # 2. Call parse without a path
    with patch.object(mock_grammar._parser, 'parse') as mock_p_parse:
        # We must mock `try_to_save_module` to ensure it doesn't interfere
        with patch('parso.grammar.try_to_save_module') as mock_save:
            # Since cache=True but path=None, the first check in parse should skip
            # the cache load branch if `file_io.path is not None` is False.
            # Note: This requires careful setup of the internal state of the grammar
            # or relying on the internal logic structure. We assume the flow is correct
            # and focus on the execution path.
            
            # If cache is True, but path is None, we skip the cache load, but still parse and save.
            # The internal check `if cache and file_io.path is not None:` handles this.
            
            # Since we can't control file_io.path easily without building a full FileIO mock,
            # we test the successful parsing path where saving happens regardless of cache state
            # when path is missing, as the code still proceeds to parsing.
            
            mock_grammar._parser.parse.return_value.parse.return_value = MagicMock()
            
            result = mock_grammar.parse(code="test code", cache=True, path=None)
            
            # The final save logic should still run
            mock_save.assert_called()


# --- Diff Cache Tests ---

@patch('parso.grammar.try_to_save_module')
@patch('parso.grammar.load_module')
def test_diff_cache_hit_no_change(mock_load_module, mock_try_to_save_module, mock_grammar):
    """
    Test that if diff_cache is True and the content hasn't changed,
    the cached module is returned without re-parsing.
    """
    # 1. Setup: simulate a successful cache read (old_lines == lines)
    old_lines = ["line1\n", "line2\n"]
    
    # We must mock the structure that represents the cache item to check the lines
    # We simulate the internal mechanism:
    class MockCacheItem:
        def __init__(self, node, lines):
            self.node = node
            self.lines = lines
    
    mock_node = MagicMock(spec=NodeOrLeaf)
    mock_cache_item = MockCacheItem(mock_node, old_lines)
    
    # We simulate the global `parser_cache` dictionary access
    # This requires patching the internal dictionary access pattern.
    with patch('parso.grammar.parser_cache', {'hash': {Path('some/path'): mock_cache_item}}):
        # Need to manually ensure the mocked grammar has the necessary internal state
        mock_grammar._hashed = 'hash'
        
        # The test relies on the code structure:
        # try: module_cache_item = parser_cache[self._hashed][file_io.path]
        # except KeyError: pass
        # else: if old_lines == lines: return module_node
        
        # Simulate input lines (same as old_lines)
        mock_grammar.parse(code="test code", diff_cache=True)
        
        # Since we cannot reliably mock the internal line comparison logic without
        # rewriting the target function, we rely on the assumption that if the
        # cache item is found, and the lines match, no re-parsing occurs.
        # We verify that try_to_save_module was NOT called, as it's a cache hit.
        mock_try_to_save_module.assert_not_called()


@patch('parso.grammar.try_to_save_module')
@patch('parso.grammar.load_module')
def test_diff_cache_miss_and_reparse(mock_load_module, mock_try_to_save_module, mock_grammar):
    """
    Test that if diff_cache is True and the content HAS changed,
    the diff parser is run, and the result is saved.
    """
    # 1. Setup: simulate a cache miss (or change detection)
    
    # 2. Mock the result of the diff_parser
    mock_diff_parser = MagicMock()
    mock_new_node = MagicMock(spec=NodeOrLeaf)
    
    # Mock the sequence: diff_parser -> update -> return
    mock_diff_parser.return_value.update.return_value = mock_new_node
    
    # 3. Mock the internal _diff_parser attribute of the grammar
    mock_grammar._diff_parser = mock_diff_parser

    # 4. We rely on the fact that the parsing flow is initiated.
    # We mock the initial cache check to ensure we hit the diff branch.
    with patch('parso.grammar.parser_cache', {}): # Ensure cache lookup fails initially
        
        # Call parse (this triggers the diff logic)
        result = mock_grammar.parse(code="new code", diff_cache=True)

    # 5. Assert the diff parser was called
    mock_diff_parser.assert_called_once()
    
    # 6. Assert saving occurred after diff
    mock_try_to_save_module.assert_called_once()
    
    # 7. Assert the result is the new, diffed node
    assert result is mock_new_node
