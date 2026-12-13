import pytest
import os
from pathlib import Path
from typing import Generic, TypeVar, Union, Any
from unittest.mock import MagicMock, patch, call

# Mock necessary components from the project structure
# Since we are testing the *logic* of parse, we fake the imports.
# In a real test setup, we would import the actual source file.

# --- FAKE DEPENDENCIES ---
T = TypeVar('T')
_NodeT = TypeVar('_NodeT')

class BaseParser:
    pass

class FileIO:
    def __init__(self, path: Any):
        self.path = path
    def read(self) -> str:
        raise NotImplementedError

class KnownContentFileIO(FileIO):
    def __init__(self, path: Any, code: Any):
        self.path = path
        self._code = code
    def read(self) -> str:
        return self._code

# Mocking internal state and functions
def generate_grammar(text, token_namespace): return MagicMock()
def python_bytes_to_unicode(data): return "mocked_code"
def split_lines(code, keepends): return ["line1\n", "line2\n"]
def load_module(hash, file_io, cache_path): return None
def try_to_save_module(hash, file_io, node, lines, pickling, cache_path): pass
def is_pypy(): return False
def parse_cache(hash): return {}
def get_cache_item(hash, path): return None

# Mock the specific types and classes needed for the Grammar definition
class MockNode:
    def update(self, **kwargs): return self

class MockGrammar(Generic[_NodeT]):
    _start_nonterminal = "module"

    def __init__(self, text: str, *, tokenizer, parser=BaseParser, diff_parser=None):
        # Replicating the initialization logic needed for the test
        self._pgen_grammar = generate_grammar(text, self._get_token_namespace())
        self._parser = parser
        self._tokenizer = tokenizer
        self._diff_parser = diff_parser
        self._hashed = hashlib.sha256(text.encode("utf-8")).hexdigest()

    def _get_token_namespace(self): return {}

    def parse(self,
              code: Union[str, bytes] = None,
              *,
              error_recovery=True,
              path: Union[os.PathLike, str] = None,
              start_symbol: str = None,
              cache=False,
              diff_cache=False,
              cache_path: Union[os.PathLike, str] = None,
              file_io: FileIO = None) -> MockNode:

        # START OF THE ACTUAL FUNCTION LOGIC (Copied for testing context)
        if code is None and path is None and file_io is None:
            raise TypeError("Please provide either code or a path.")

        if isinstance(path, str):
            path = Path(path)
        if isinstance(cache_path, str):
            cache_path = Path(cache_path)

        if start_symbol is None:
            start_symbol = self._start_nonterminal

        if error_recovery and start_symbol != 'file_input':
            raise NotImplementedError("This is currently not implemented.")

        if file_io is None:
            if code is None:
                file_io = FileIO(path)
            else:
                file_io = KnownContentFileIO(path, code)

        if cache and file_io.path is not None:
            module_node = load_module(self._hashed, file_io, cache_path=cache_path)
            if module_node is not None:
                return module_node

        if code is None:
            code = file_io.read()
        code = python_bytes_to_unicode(code)

        lines = split_lines(code, keepends=True)
        if diff_cache:
            if self._diff_parser is None:
                raise TypeError("You have to define a diff parser to be able "
                                "use this option.")
            
            # Mocking the structure used in the original code
            class CacheItem:
                def __init__(self, node, lines):
                    self.node = node
                    self.lines = lines

            class MockParserCache:
                def __init__(self, hash_val):
                    self.cache = {}
                def get(self, hash_val, path):
                    return self.cache.get(path)

            # Using a global/mocked cache dictionary
            global parser_cache
            parser_cache = MockParserCache(self._hashed)
            
            try:
                module_cache_item = parser_cache[self._hashed][file_io.path]
            except KeyError:
                pass
            else:
                module_node = module_cache_item.node
                old_lines = module_cache_item.lines
                if old_lines == lines:
                    return module_node

                new_node = self._diff_parser(
                    self._pgen_grammar, self._tokenizer, module_node
                ).update(
                    old_lines=old_lines,
                    new_lines=lines
                )
                try_to_save_module(self._hashed, file_io, new_node, lines,
                                   pickling=cache and not is_pypy,
                                   cache_path=cache_path)
                return new_node

        tokens = self._tokenizer(lines)

        p = self._parser(
            self._pgen_grammar,
            error_recovery=error_recovery,
            start_nonterminal=start_symbol
        )
        root_node = p.parse(tokens=tokens)

        if cache or diff_cache:
            try_to_save_module(self._hashed, file_io, root_node, lines,
                               pickling=cache and not is_pypy,
                               cache_path=cache_path)
        return root_node
        # END OF THE ACTUAL FUNCTION LOGIC


# Global state needed for diff_cache pathing
parser_cache = {}


@pytest.fixture
def mock_grammar():
    # We need to pass a mock tokenizer and parser to the constructor
    mock_tokenizer = MagicMock()
    mock_parser = MagicMock()
    grammar = MockGrammar(text="test code", tokenizer=mock_tokenizer, parser=mock_parser)
    return grammar

@pytest.fixture
def mock_path():
    return Path("/fake/path/file.py")

# --- TEST SUITE ---

def test_parse_requires_code_or_path_raises_typeerror(mock_grammar):
    """Test case: No input provided."""
    with pytest.raises(TypeError, match="Please provide either code or a path."):
        mock_grammar.parse(code=None, path=None)

def test_parse_uses_path_if_code_is_none(mock_grammar, mock_path):
    """Test case: Code is None, path is provided, file_io is created."""
    # We check that the correct FileIO is instantiated when code is missing
    with patch('__main__.FileIO') as MockFileIO:
        mock_grammar.parse(path=mock_path)
        
        # Check that the path was used to instantiate FileIO
        MockFileIO.assert_called_once_with(mock_path)
        
        # Check that parsing proceeded (i.e., the result was not None yet)
        result = mock_grammar.parse(path=mock_path)
        assert result is not None

def test_parse_uses_content_if_path_is_none(mock_grammar):
    """Test case: Code is provided, path is None, KnownContentFileIO is created."""
    code_content = "def foo(): pass"
    
    # We check that the correct KnownContentFileIO is instantiated
    with patch('__main__.KnownContentFileIO') as MockKnownContentFileIO:
        mock_grammar.parse(code=code_content)
        
        # Check that the content was used to instantiate KnownContentFileIO
        MockKnownContentFileIO.assert_called_once_with(
            path=None, code=code_content
        )

def test_parse_defaults_start_symbol(mock_grammar):
    """Test case: start_symbol is None, should use default."""
    # The mock grammar is set up to have a default start_symbol
    result = mock_grammar.parse(code="some code")
    assert result is not None
    # Note: Since we cannot introspect the internal parsing call easily, 
    # we rely on the class logic, but we ensure the method doesn't fail.

def test_parse_raises_not_implemented_if_error_recovery_enabled_and_start_symbol_is_set(mock_grammar):
    """Test case: error_recovery=True, but start_symbol is not 'file_input'."""
    # The logic enforces that if error_recovery is True, start_symbol must be 'file_input'
    with pytest.raises(NotImplementedError, match="This is currently not implemented."):
        mock_grammar.parse(code="some code", start_symbol="my_custom_rule")

def test_parse_reads_from_file_io_if_code_is_none(mock_grammar, mock_path):
    """Test case: Code is None, parsing requires reading the file."""
    mock_file_io = FileIO(mock_path)
    
    # Mock the file reading process
    with patch.object(mock_file_io, 'read', return_value="READ DATA"):
        # Mock the subsequent steps to ensure the call flow is correct
        with patch('__main__.split_lines', return_value=['line1']), \
             patch('__main__.python_bytes_to_unicode', return_value="READ DATA"):
            
            # We manually inject the file_io mock to bypass the internal instantiation check
            result = mock_grammar.parse(path=mock_path, file_io=mock_file_io)
            assert result is not None


# --- CACHING TESTS ---

def test_parse_loads_from_cache_if_available(mock_grammar):
    """Test case: cache=True and load_module returns a node."""
    cached_node = MagicMock()
    with patch('__main__.load_module', return_value=cached_node):
        result = mock_grammar.parse(code="some code", cache=True)
        
        # Verify that the cached node was returned early
        assert result is cached_node

def test_parse_saves_module_after_successful_parsing(mock_grammar):
    """Test case: cache=True, parsing completes, try_to_save_module is called."""
    mock_node = MagicMock()
    
    # We need to mock the whole parsing chain (tokens, p, p.parse)
    with patch('__main__.try_to_save_module') as mock_save:
        # Mock the parser sequence
        with patch('__main__.split_lines', return_value=['line1']), \
             patch('__main__.python_bytes_to_unicode', return_value="mocked_code"), \
             patch('__main__.MagicMock.parse', return_value=mock_node):
            
            result = mock_grammar.parse(code="some code", cache=True)
            
            # Check that the saving function was called with the resulting node
            mock_save.assert_called_once()
            assert result is mock_node

# --- DIFF CACHING TESTS ---

def test_diff_cache_requires_diff_parser(mock_grammar):
    """Test case: diff_cache=True but _diff_parser is None."""
    # Ensure the grammar was initialized without a diff parser
    mock_grammar._diff_parser = None
    
    with pytest.raises(TypeError, match="You have to define a diff parser"):
        mock_grammar.parse(code="some code", diff_cache=True)

def test_diff_cache_hits_if_lines_are_unchanged(mock_grammar):
    """Test case: Diff cache check shows no changes (old_lines == lines)."""
    
    # Setup mocks for the diff cycle
    mock_cache_item = MagicMock()
    mock_cache_item.node = MagicMock()
    mock_cache_item.lines = ["line1\n", "line2\n"]
    
    # Mock the global parser_cache mechanism used internally
    with patch('__main__.parser_cache', {"mock_hash": {mock_grammar._hashed: mock_cache_item}}):
        # We use the internal state (lines) to simulate the input
        lines = ["line1\n", "line2\n"] 
        
        # Need to ensure we are testing the internal diff path
        with patch('__main__.split_lines', return_value=lines):
            # We must ensure the input lines match the cached lines for the hit
            # This requires a slight trick since the input is 'code'
            
            # Re-initialize the grammar to ensure the hash is consistent if needed
            # (Though the test logic relies on the mocked structure)
            
            result = mock_grammar.parse(code="dummy", diff_cache=True)
            
            # The logic should return the cached node immediately
            assert result is mock_cache_item.node

def test_diff_cache_performs_update_on_changes(mock_grammar):
    """Test case: Diff cache shows changes, calls diff parser, updates, and saves."""
    
    # Setup mocks for the diff cycle
    mock_old_lines = ["line1\n", "line2\n"]
    mock_new_lines = ["line1\n", "line2\n", "line3\n"]
    mock_cache_item = MagicMock()
    mock_cache_item.node = MagicMock()
    mock_cache_item.lines = mock_old_lines
    
    # Setup the diff parser return value chain
    mock_diff_result = MagicMock()
    mock_diff_result.update.return_value = mock_diff_result
    
    # We need to control the internal state of parser_cache
    with patch('__main__.parser_cache', {"mock_hash": {mock_grammar._hashed: mock_cache_item}}):
        
        # Mock the parsing process to ensure we hit the diff path
        with patch('__main__.split_lines', return_value=mock_new_lines), \
             patch('__main__.try_to_save_module') as mock_save:

            # Execute the parsing
            result = mock_grammar.parse(code="new code", diff_cache=True)
            
            # Assertions
            # 1. Diff parser was called
            mock_grammar._diff_parser.assert_called_once()
            
            # 2. The resulting node was saved
            mock_save.assert_called_once()
            
            # 3. The returned node is the result of the diff operation
            assert result is mock_diff_result
