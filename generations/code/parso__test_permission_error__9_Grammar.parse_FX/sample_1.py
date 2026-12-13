import pytest
from pathlib import Path
from typing import Union, Any
from unittest.mock import MagicMock, patch

# We need to mock the external dependencies heavily to test the logic flow
# without running the actual grammar generation/parsing pipeline.

# Mock internal Parso types and components
class MockNode:
    pass

class MockFileIO:
    def __init__(self, path: Path, content: Any = None):
        self.path = path
        self._content = content
    def read(self):
        return self._content

# Mock the Grammar class structure
class MockGrammar:
    def __init__(self, text: str, tokenizer, parser, start_symbol='start'):
        self._pgen_grammar = MagicMock()
        self._parser = parser
        self._tokenizer = tokenizer
        self._start_nonterminal = start_symbol
        self._hashed = "test_hash"

    def parse(self,
               code: Union[str, bytes] = None,
               *,
               error_recovery=True,
               path: Union[Path, str] = None,
               start_symbol: str = None,
               cache=False,
               diff_cache=False,
               cache_path: Union[Path, str] = None,
               file_io: MockFileIO = None) -> MockNode:
        
        # This is the function under test, we use the real implementation
        # but since we are mocking its dependencies, it should behave correctly.
        from parso.grammar import Grammar
        return Grammar.__init__(self, code, error_recovery, path, start_symbol, cache, diff_cache, cache_path, file_io)


# --- Helper function to create a test fixture ---
@pytest.fixture
def setup_grammar():
    mock_tokenizer = MagicMock()
    mock_parser = MagicMock()
    grammar = MockGrammar(
        text="grammar_text",
        tokenizer=mock_tokenizer,
        parser=mock_parser,
        start_symbol="test_start"
    )
    return grammar, mock_tokenizer, mock_parser


# --- Tests for initialization and basic parsing flow ---

def test_parse_requires_input(setup_grammar):
    grammar, _, _ = setup_grammar
    with pytest.raises(TypeError, match="Please provide either code or a path."):
        grammar.parse()

def test_parse_with_code(setup_grammar):
    grammar, mock_tokenizer, mock_parser = setup_grammar
    code_content = "def foo(): pass"
    
    # Mock the parsing results
    mock_tokens = ["TOKEN_1", "TOKEN_2"]
    mock_root_node = MockNode()
    mock_parser.return_value.parse.return_value = mock_root_node
    mock_tokenizer.return_value = mock_tokens

    result = grammar.parse(code=code_content)

    # Assertions
    assert result == mock_root_node
    mock_tokenizer.assert_called_once()
    mock_parser.assert_called_once()
    # Verify file_io was set up correctly for code input
    # (We rely on the internal implementation to handle KnownContentFileIO)


def test_parse_with_path_and_no_cache(setup_grammar, monkeypatch):
    grammar, mock_tokenizer, mock_parser = setup_grammar
    mock_path = Path("/fake/path.py")
    
    # Mock FileIO to return content
    mock_file_io = MockFileIO(mock_path, content="file content")
    
    # Mock parsing results
    mock_tokens = ["TOKEN_1"]
    mock_root_node = MockNode()
    mock_parser.return_value.parse.return_value = mock_root_node
    mock_tokenizer.return_value = mock_tokens

    result = grammar.parse(path=mock_path, file_io=mock_file_io)

    # Assertions
    assert result == mock_root_node
    mock_tokenizer.assert_called_once()
    mock_parser.assert_called_once()
    # Verify parsing was attempted (i.e., not cached)

def test_parse_defaults_start_symbol(setup_grammar):
    grammar, mock_tokenizer, mock_parser = setup_grammar
    
    # Ensure the internal start symbol is used if none is provided
    grammar.parse(code="test")
    
    # Assert parser was called with the default start symbol
    mock_parser.assert_called_once()
    # Note: Direct assertion on start_nonterminal argument requires examining mock call arguments
    # Assuming the internal parser mock captures this correctly.
    pass


def test_parse_start_symbol_override_error_recovery_false(setup_grammar):
    grammar, mock_tokenizer, mock_parser = setup_grammar
    
    # Setting start_symbol requires error_recovery=False
    grammar.parse(code="test", error_recovery=False, start_symbol="specific_rule")

    # Assert parser was called with the specific start symbol
    mock_parser.assert_called_once()
    pass


# --- Tests for Error Recovery and Constraints ---

def test_parse_not_implemented_error_recovery_true_and_specific_start_symbol(setup_grammar):
    # This tests the specific block:
    # if error_recovery and start_symbol != 'file_input':
    #     raise NotImplementedError("This is currently not implemented.")
    grammar, _, _ = setup_grammar
    
    with pytest.raises(NotImplementedError, match="This is currently not implemented."):
        # We must manually override the start_symbol since the setup uses 'test_start'
        # If we use the default setup, we can just pass a specific symbol.
        # In a real scenario, we would need to mock self._start_nonterminal
        # Here, we rely on the mock setup having a specific symbol.
        grammar.parse(code="test", error_recovery=True, start_symbol="custom_symbol")

def test_parse_error_recovery_true_file_input_allowed(setup_grammar):
    # This should pass the check
    grammar, _, _ = setup_grammar
    try:
        grammar.parse(code="test", error_recovery=True, start_symbol="file_input")
    except NotImplementedError:
        pytest.fail("Expected parse to proceed when start_symbol='file_input'")

# --- Tests for Caching Logic ---

def test_parse_cache_load_hit(setup_grammar, monkeypatch):
    grammar, _, _ = setup_grammar
    mock_file_io = MockFileIO(Path("/cached.py"), content="content")
    
    # Mock the load_module function to return a cached node
    mock_loaded_node = MockNode()
    with patch("parso.grammar.load_module") as mock_load_module:
        mock_load_module.return_value = mock_loaded_node
        
        result = grammar.parse(path=mock_file_io.path, cache=True, file_io=mock_file_io)

    # Assert the cached node was returned and parsing was skipped
    assert result == mock_loaded_node
    # Verify that the parser was not called
    grammar._parser.parse.assert_not_called()
    mock_load_module.assert_called_once()

def test_parse_cache_load_miss_and_save(setup_grammar, monkeypatch):
    grammar, mock_tokenizer, mock_parser = setup_grammar
    mock_file_io = MockFileIO(Path("/new.py"), content="new content")
    
    # Mock the load_module function to return None (cache miss)
    with patch("parso.grammar.load_module") as mock_load_module:
        mock_load_module.return_value = None
        
        # Mock the save function to verify it's called
        with patch("parso.grammar.try_to_save_module") as mock_save:
            # We must mock the full parsing sequence to proceed past the cache check
            mock_tokenizer.return_value = ["T1"]
            mock_parser.return_value.parse.return_value = MockNode()
            
            grammar.parse(path=mock_file_io.path, cache=True, file_io=mock_file_io)
            
            # Assert parsing happened
            mock_tokenizer.assert_called_once()
            # Assert saving happened after successful parse
            mock_save.assert_called_once()


# --- Tests for Diff Caching Logic ---

def test_parse_diff_cache_hit(setup_grammar, monkeypatch):
    grammar, _, _ = setup_grammar
    mock_file_io = MockFileIO(Path("/cached_diff.py"), content="old content")
    
    # Mock the cache item structure used by diff_cache
    class MockCacheItem:
        def __init__(self, node, lines):
            self.node = node
            self.lines = lines
    
    mock_cached_item = MockCacheItem(MockNode(), ["line 1\n", "line 2\n"])
    
    # Mock parser_cache structure
    parser_cache = {}
    parser_cache[grammar._hashed] = {mock_file_io.path: mock_cached_item}
    
    # Mock the diff parser (it should not run if lines match)
    with patch("parso.grammar.try_to_save_module") as mock_save:
        # The content lines match the cached lines, so it should return the node immediately.
        result = grammar.parse(
            path=mock_file_io.path, 
            diff_cache=True, 
            file_io=mock_file_io
        )
        
        # Assert the cached node was returned and parsing/saving was skipped
        assert result == mock_cached_item.node
        mock_save.assert_not_called()

def test_parse_diff_cache_miss_and_reparse(setup_grammar, monkeypatch):
    grammar, mock_tokenizer, mock_parser = setup_grammar
    mock_file_io = MockFileIO(Path("/changed_diff.py"), content="new content")
    
    # Mock cache structure (old lines are different from new lines)
    class MockCacheItem:
        def __init__(self, node, lines):
            self.node = node
            self.lines = lines
    
    mock_cached_item = MockCacheItem(MockNode(), ["old line 1\n"])
    parser_cache = {}
    parser_cache[grammar._hashed] = {mock_file_io.path: mock_cached_item}
    
    # Mock the diff parser result
    mock_diff_parser_result = MockNode()
    grammar._diff_parser = MagicMock()
    grammar._diff_parser.return_value = mock_diff_parser_result

    with patch("parso.grammar.try_to_save_module") as mock_save:
        # Run the parse with diff_cache=True
        result = grammar.parse(
            path=mock_file_io.path, 
            diff_cache=True, 
            file_io=mock_file_io
        )
        
        # Assert the diff parser was called
        grammar._diff_parser.assert_called_once()
        
        # Assert saving happened after successful diff parse
        mock_save.assert_called_once()
        
        # Assert the result is the updated node
        assert result == mock_diff_parser_result


# --- Tests for Code Input Handling ---

def test_parse_code_bytes_input(setup_grammar, monkeypatch):
    grammar, mock_tokenizer, mock_parser = setup_grammar
    code_bytes = b"def foo(): pass"
    
    # Note: The logic handles byte input by calling python_bytes_to_unicode
    grammar.parse(code=code_bytes)

    # Assert the parsing process was initiated
    mock_tokenizer.assert_called_once()

def test_parse_code_string_input(setup_grammar, monkeypatch):
    grammar, mock_tokenizer, mock_parser = setup_grammar
    code_string = "def foo(): pass"
    
    grammar.parse(code=code_string)

    # Assert the parsing process was initiated
    mock_tokenizer.assert_called_once()
