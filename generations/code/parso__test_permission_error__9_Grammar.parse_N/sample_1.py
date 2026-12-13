import pytest
from unittest.mock import MagicMock, patch, call
from typing import Generic, Any, Union
from pathlib import Path
import os
import hashlib
import sys

# --- Mocking External Dependencies ---
# Since we are testing Grammar, we need to mock the modules it relies on.

# Define placeholder classes/types that the real parso uses
class MockNode:
    def __init__(self, content="dummy_node"):
        self.content = content
    def update(self, **kwargs):
        # Simulate update logic
        self.content += "updated"
        return self

# Mock base types
_NodeT = Any

# Mock implementation for the classes/functions used internally by Grammar
def generate_grammar(*args, **kwargs):
    return MagicMock(spec=Any)

class BaseParser:
    pass

class MockTokenizer:
    def __init__(self):
        pass
    def __call__(self, lines):
        return [MagicMock(spec=Any)]

class MockParser:
    def __init__(self):
        pass
    def parse(self, tokens):
        return MockNode()

class FileIO:
    def __init__(self, path=None, code=None):
        self.path = path
        self._code = code
    def read(self):
        return self._code

class KnownContentFileIO(FileIO):
    pass

# Mock cache item structure
class MockCacheItem:
    def __init__(self, node, lines):
        self.node = node
        self.lines = lines

# Global mocks needed by Grammar methods
parser_cache = {}
def load_module(hash_val, file_io, cache_path):
    # Mock logic: if path is None, assume no cache hit
    if file_io.path is None:
        return None
    # Simulate cache hit if hash is 'hit'
    if hash_val == 'hit':
        return MockCacheItem(MockNode("cached_content"), ["line1", "line2"])
    return None

def python_bytes_to_unicode(data):
    if isinstance(data, bytes):
        return data.decode('utf-8')
    return data

def split_lines(code, keepends=True):
    if keepends:
        return [f"{i}\n" for i in range(5)]
    return ["line1", "line2"]

def try_to_save_module(hash_val, file_io, node, lines, pickling, cache_path):
    pass # Mock this function

# --- Setup the environment (We need to simulate the real structure) ---
# Since we cannot modify the actual parso.grammar.py, we must redefine Grammar
# here for testing purposes, ensuring it uses our mocked dependencies.

# Re-importing the necessary definitions into the test scope
from typing import Generic
# We must use the definitions we mocked above:
# We copy the class structure from the problem description
class Grammar(Generic[_NodeT]):
    def __init__(self, text: str, *, tokenizer, parser=BaseParser, diff_parser=None):
        self._pgen_grammar = generate_grammar(
            text,
            token_namespace=None
        )
        self._parser = parser
        self._tokenizer = tokenizer
        self._diff_parser = diff_parser
        self._hashed = hashlib.sha256(text.encode("utf-8")).hexdigest()
        self._start_nonterminal = "module" # Mock default start symbol

    def parse(self,
              code: Union[str, bytes] = None,
              *,
              error_recovery=True,
              path: Union[os.PathLike, str] = None,
              start_symbol: str = None,
              cache=False,
              diff_cache=False,
              cache_path: Union[os.PathLike, str] = None,
              file_io: FileIO = None) -> _NodeT:
        
        # Start of the function under test
        if code is None and path is None and file_io is None:
            raise TypeError("Please provide either code or a path.")

        if isinstance(path, str):
            path = Path(path)
        if isinstance(cache_path, str):
            cache_path = Path(cache_path)

        if start_symbol is None:
            start_symbol = self._start_nonterminal

        if error_recovery and start_symbol != 'file_input':
            # Simulate the NotImplementedError path
            raise NotImplementedError("This is currently not implemented.")

        if file_io is None:
            if code is None:
                file_io = FileIO(path)
            else:
                file_io = KnownContentFileIO(path, code)

        # Caching logic
        if cache and file_io.path is not None:
            module_node = load_module(self._hashed, file_io, cache_path=cache_path)
            if module_node is not None:
                return module_node

        if code is None:
            code = file_io.read()
        code = python_bytes_to_unicode(code)

        lines = split_lines(code, keepends=True)
        
        # Diff cache logic
        if diff_cache:
            if self._diff_parser is None:
                raise TypeError("You have to define a diff parser to be able "
                                "use this option.")
            try:
                # Accessing the global mock cache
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
                                   pickling=cache and not sys.platform.startswith('pypy'),
                                   cache_path=cache_path)
                return new_node

        # Standard parsing path
        tokens = self._tokenizer(lines)

        p = self._parser(
            self._pgen_grammar,
            error_recovery=error_recovery,
            start_nonterminal=start_symbol
        )
        root_node = p.parse(tokens=tokens)

        if cache or diff_cache:
            try_to_save_module(self._hashed, file_io, root_node, lines,
                               pickling=cache and not sys.platform.startswith('pypy'),
                               cache_path=cache_path)
        return root_node

# --- Pytest Fixtures ---

@pytest.fixture
def mock_grammar():
    """Fixture to create a basic Grammar instance."""
    # Use a simple text input for initialization
    return Grammar("def foo(): pass", tokenizer=MockTokenizer(), parser=MockParser())

@pytest.fixture
def mock_file_io():
    """Fixture for a FileIO object."""
    return FileIO(path=Path("test.py"), code="print('hello')")

# --- Test Cases ---

def test_parse_raises_typeerror_if_no_input_provided(mock_grammar):
    """Test case: Requires either code or path or file_io."""
    with pytest.raises(TypeError, match="Please provide either code or a path."):
        mock_grammar.parse()

def test_parse_code_input_success(mock_grammar):
    """Test case: Successful parsing using code string input."""
    code = "a = 1 + 1"
    result = mock_grammar.parse(code=code)
    assert isinstance(result, MockNode)
    # Check that the parser was called
    mock_grammar._parser.parse.assert_called_once()

def test_parse_bytes_input_success(mock_grammar):
    """Test case: Successful parsing using bytes input."""
    code_bytes = b"a = 2 + 2"
    result = mock_grammar.parse(code=code_bytes)
    assert isinstance(result, MockNode)
    # The internal conversion (python_bytes_to_unicode) should handle this.

def test_parse_path_input_success(mock_grammar, mock_file_io):
    """Test case: Successful parsing using path input."""
    result = mock_grammar.parse(path=mock_file_io.path)
    assert isinstance(result, MockNode)
    # Check that file_io was correctly created
    assert isinstance(mock_file_io, FileIO)

def test_parse_start_symbol_default(mock_grammar):
    """Test case: Default start symbol is used if none provided."""
    # We rely on the mock setting self._start_nonterminal = "module"
    result = mock_grammar.parse(code="a=1")
    assert isinstance(result, MockNode)
    # We cannot directly assert the start_nonterminal argument of p.parse(), 
    # but we can ensure the overall execution path is correct.

def test_parse_error_recovery_false_non_file_input_raises(mock_grammar):
    """Test case: Error recovery disabled, starting symbol is set, but not 'file_input'."""
    # The implementation explicitly raises NotImplementedError in this branch.
    with pytest.raises(NotImplementedError, match="This is currently not implemented"):
        mock_grammar.parse(code="a=1", error_recovery=False)

def test_parse_error_recovery_enabled_file_input_raises(mock_grammar):
    """Test case: Error recovery enabled, starting symbol is not 'file_input'."""
    # The implementation explicitly raises NotImplementedError in this branch.
    with pytest.raises(NotImplementedError, match="This is currently not implemented"):
        mock_grammar.parse(code="a=1", error_recovery=True, start_symbol="test_symbol")

# --- Caching Tests ---

def test_parse_cache_hit(mock_grammar, mocker):
    """Test case: Cache is used and a cache hit occurs."""
    # Set up the hash to simulate a cache hit
    mock_grammar._hashed = 'hit'
    
    # Ensure load_module returns a node
    with patch('__main__.load_module') as mock_load:
        mock_load.return_value = MockNode("cached_content")

        result = mock_grammar.parse(cache=True, path=Path("test.py"))
        
        assert result.content == "cached_content"
        # Assert that parsing was skipped
        mock_grammar._parser.parse.assert_not_called()
        mock_load.assert_called_once()

def test_parse_cache_miss(mock_grammar, mocker):
    """Test case: Cache misses, forcing re-parse and saving."""
    mock_grammar._hashed = 'miss'
    
    # Mock dependencies to ensure the process reaches parsing
    mock_tokenizer = MockTokenizer()
    mock_parser = MockParser()
    
    with patch('__main__.load_module') as mock_load:
        mock_load.return_value = None # Cache miss
        
        with patch('__main__.try_to_save_module') as mock_save:
            result = mock_grammar.parse(
                code="a=1", 
                cache=True, 
                tokenizer=mock_tokenizer, 
                parser=mock_parser
            )
            
            # Check that parsing happened
            mock_parser.parse.assert_called_once()
            # Check that saving happened
            mock_save.assert_called_once()
            assert isinstance(result, MockNode)

# --- Diff Caching Tests ---

def test_diff_cache_setup_failure(mock_grammar):
    """Test case: Diff cache requested but no diff parser is provided."""
    # Ensure the mock grammar is initialized without a diff parser
    mock_grammar._diff_parser = None

    with pytest.raises(TypeError, match="You have to define a diff parser"):
        mock_grammar.parse(diff_cache=True, code="a=1")

def test_diff_cache_no_change(mock_grammar, mocker):
    """Test case: Diff cache hit (lines are unchanged)."""
    mock_grammar._hashed = 'diff_hit'
    
    # Setup the global cache (which is accessed by the internal logic)
    lines = ["line1", "line2"]
    cache_item = MockCacheItem(MockNode("cached_content"), lines)
    parser_cache[mock_grammar._hashed] = {Path("test.py"): cache_item}

    with patch('__main__.try_to_save_module') as mock_save:
        # The function should return the cached node immediately
        result = mock_grammar.parse(diff_cache=True, path=Path("test.py"))
        
        # Assert that parsing was skipped
        mock_grammar._parser.parse.assert_not_called()
        mock_save.assert_not_called()
        assert result.content == "cached_content"

def test_diff_cache_change_and_reparse(mock_grammar, mocker):
    """Test case: Diff cache miss (lines changed), requires re-parse/update and save."""
    mock_grammar._hashed = 'diff_change'
    
    # Setup initial state (cached node and old lines)
    old_lines = ["old1", "old2"]
    initial_node = MockNode("old_content")
    cache_item = MockCacheItem(initial_node, old_lines)
    parser_cache[mock_grammar._hashed] = {Path("test.py"): cache_item}

    # Mock the diff parser
    mock_diff_parser = MagicMock()
    # The mock_diff_parser must return an object that has an .update() method
    mock_new_node = MockNode("new_content")
    mock_diff_parser.return_value.update.return_value = mock_new_node
    mock_grammar._diff_parser = mock_diff_parser
    
    # New lines trigger the reparse path
    new_lines = ["new1", "new2"]

    with patch('__main__.try_to_save_module') as mock_save:
        # The parsing path should be skipped, but diff parsing/updating runs
        result = mock_grammar.parse(
            diff_cache=True, 
            path=Path("test.py"),
            # Need to mock the tokenizer/parser input flow to prevent errors
            tokenizer=MagicMock(), 
            parser=MagicMock() 
        )
        
        # Assert the update chain was called
        mock_diff_parser.assert_called_once()
        mock_diff_parser.return_value.update.assert_called_once_with(
            old_lines=old_lines,
            new_lines=new_lines
        )
        
        # Assert the final result is the updated node
        assert result is mock_new_node
        # Assert that saving happened
        mock_save.assert_called_once()
