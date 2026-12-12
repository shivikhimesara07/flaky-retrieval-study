import pytest
import os
from pathlib import Path
from unittest.mock import Mock, patch
from typing import Any, Union, List

# Assuming necessary internal dependencies for Parso testing
# We need the actual classes/functions to test the flow, but we will mock their behavior.
from parso.grammar import Grammar
from parso.tree import NodeOrLeaf
from parso.file_io import FileIO, KnownContentFileIO
from parso.parser import BaseParser
from parso.grammar import generate_grammar # Although we won't call it, it's part of setup
from parso.token import Token
from parso.exceptions import ParseError

# Mocking helper classes/functions
class MockTokenizer:
    def __call__(self, lines: List[str]) -> List[Token]:
        # Dummy tokenizer output
        return [Mock(spec=Token) for _ in lines]

class MockParser:
    def __init__(self, grammar, error_recovery, start_nonterminal):
        pass
    def parse(self, tokens: List[Token]) -> NodeOrLeaf:
        return Mock(spec=NodeOrLeaf)

# Utility function to create a mock Grammar instance
def setup_grammar():
    mock_tokenizer = MockTokenizer()
    mock_parser = MockParser(Mock(), error_recovery=True, start_nonterminal='module')
    
    # Simulate the Grammar initialization structure
    grammar = Grammar(
        text="def foo(): pass", 
        tokenizer=mock_tokenizer, 
        parser=mock_parser
    )
    # Set internal mock attributes required by the method under test
    grammar._start_nonterminal = 'module'
    grammar._pgen_grammar = Mock()
    grammar._tokenizer = mock_tokenizer
    grammar._parser = mock_parser
    return grammar

# --- Tests ---

@pytest.mark.parametrize("code, path, file_io_type", [
    (None, None, None),
    ("print('hello')", None, None),
    (None, "/path/to/file", None)
])
def test_parse_input_validation(code, path, file_io_type):
    """Tests that input must be provided."""
    grammar = setup_grammar()
    
    if code is None and path is None and file_io_type is None:
        with pytest.raises(TypeError) as excinfo:
            grammar.parse()
        assert "Please provide either code or a path." in str(excinfo.value)
    
    # If we pass something, we expect it not to raise TypeError here.
    if code is not None or path is not None:
        try:
            grammar.parse(code=code if code is not None else None, path=path if path is not None else None)
        except TypeError:
            pytest.fail("Should not raise TypeError when input is provided.")


@patch("parso.grammar.KnownContentFileIO", autospec=True)
@patch("parso.grammar.FileIO", autospec=True)
@patch("parso.grammar.load_module", autospec=True)
def test_parse_cache_hit(mock_load_module, mock_file_io, mock_known_content_fileio):
    """Tests successful cache load."""
    grammar = setup_grammar()
    
    # Setup mocks
    mock_file_io_instance = Mock(spec=FileIO)
    mock_file_io_instance.path = Path("/test/file.py")
    mock_load_module.return_value = Mock(spec=NodeOrLeaf) # Cached module node
    
    # Mock the file I/O creation based on whether code is provided or not
    mock_known_content_fileio.return_value = mock_file_io_instance

    # Execute
    result = grammar.parse(
        code="dummy code", 
        cache=True, 
        file_io=None # Forces FileIO creation
    )

    # Assertions
    mock_known_content_fileio.assert_called_once()
    mock_load_module.assert_called_once()
    assert result == mock_load_module.return_value

@patch("parso.grammar.KnownContentFileIO", autospec=True)
@patch("parso.grammar.load_module", autospec=True)
def test_parse_cache_miss_and_save(mock_load_module, mock_known_content_fileio):
    """Tests cache miss, parsing, and subsequent saving."""
    grammar = setup_grammar()
    
    # Mock the file I/O instance
    mock_file_io_instance = Mock(spec=FileIO)
    mock_file_io_instance.path = Path("/test/file.py")
    
    # Ensure cache lookup fails (returns None)
    mock_load_module.return_value = None
    mock_known_content_fileio.return_value = mock_file_io_instance
    
    # Mock save function
    with patch("parso.grammar.try_to_save_module", autospec=True) as mock_save:
        # Execute
        result = grammar.parse(
            code="print('hello')", 
            cache=True, 
            file_io=None
        )

        # Assertions
        mock_load_module.assert_called_once()
        mock_save.assert_called_once()
        assert result is not None
        assert result != mock_load_module.return_value # Should be the newly parsed node


@patch("parso.grammar.try_to_save_module", autospec=True)
def test_parse_error_recovery_enabled(mock_save):
    """Tests parsing with error recovery enabled (returns error node)."""
    grammar = setup_grammar()
    
    # Mock the parser to return an error node when parsing bad code
    grammar._parser.parse = Mock(return_value=Mock(spec=NodeOrLeaf))
    
    bad_code = "def foo(" # Syntax error
    
    # Mock file I/O to treat code as supplied
    with patch("parso.grammar.KnownContentFileIO", return_value=Mock(spec=FileIO)):
        result = grammar.parse(code=bad_code, error_recovery=True)

    # Assertions
    assert result is not None
    # We assume the parser returns an error node structure when recovery is on.
    # Since we mocked the parser, we just check that the flow completes and saves.
    mock_save.assert_called_once()


@patch("parso.grammar.try_to_save_module", autospec=True)
def test_parse_error_recovery_disabled_raises_parseerror(mock_save):
    """Tests parsing with error recovery disabled (raises ParseError)."""
    grammar = setup_grammar()
    
    # Mock the parser to raise an error
    grammar._parser.parse = Mock(side_effect=ParseError("Syntax Error"))
    
    bad_code = "def foo("
    
    with patch("parso.grammar.KnownContentFileIO", return_value=Mock(spec=FileIO)):
        with pytest.raises(ParseError) as excinfo:
            grammar.parse(code=bad_code, error_recovery=False)
        
        assert "Syntax Error" in str(excinfo.value)
        # Ensure saving did not happen after failure
        mock_save.assert_not_called()


def test_parse_start_symbol_default(grammar: Grammar):
    """Tests that the start_symbol defaults correctly."""
    grammar = setup_grammar()
    
    # When called without start_symbol, it should use the internal default
    with patch("parso.grammar.KnownContentFileIO", return_value=Mock(spec=FileIO)):
        result = grammar.parse(code="test")
        # We verify the parser was called with the internal default
        assert grammar._parser.parse.called 


def test_parse_start_symbol_override(grammar: Grammar):
    """Tests overriding the start_symbol."""
    grammar = setup_grammar()
    
    # Mock the parser to verify the argument
    mock_parser_instance = MockParser(Mock(), error_recovery=True, start_nonterminal=None)
    grammar._parser = mock_parser_instance
    
    with patch("parso.grammar.KnownContentFileIO", return_value=Mock(spec=FileIO)):
        grammar.parse(code="test", start_symbol="custom_rule")
        
        # Verify the parser was initialized with the custom symbol
        mock_parser_instance.parse.assert_called()


def test_parse_not_implemented_error_recovery(grammar: Grammar):
    """Tests the NotImplementedError when error_recovery is True and start_symbol is set (and not 'file_input')."""
    grammar = setup_grammar()

    # Set a specific start symbol different from the allowed 'file_input'
    grammar._start_nonterminal = 'module' 

    with pytest.raises(NotImplementedError) as excinfo:
        # This path triggers the explicit check inside Grammar.parse
        grammar.parse(code="test", error_recovery=True, start_symbol="module")
    
    assert "This is currently not implemented." in str(excinfo.value)


@patch("parso.grammar.try_to_save_module", autospec=True)
@patch("parso.grammar.KnownContentFileIO", autospec=True)
def test_parse_diff_cache_no_change(mock_known_content_fileio, mock_save):
    """Tests diff_cache when the content has not changed (should return cached node)."""
    grammar = setup_grammar()
    
    # Setup diff cache item: old lines == new lines
    mock_module_node = Mock(spec=NodeOrLeaf)
    mock_cache_item = Mock()
    mock_cache_item.node = mock_module_node
    mock_cache_item.lines = ["line1", "line2"]
    
    # Mock parser_cache lookup
    with patch("parso.grammar.parser_cache", new={grammar._hashed: {Path("/test/file.py"): mock_cache_item}}):
        
        # Setup FileIO
        mock_file_io_instance = Mock(spec=FileIO)
        mock_file_io_instance.path = Path("/test/file.py")
        mock_known_content_fileio.return_value = mock_file_io_instance
        
        # Execute: New code matches cached lines
        result = grammar.parse(
            code="line1\nline2\n", 
            diff_cache=True
        )
        
        # Assertions
        mock_save.assert_not_called()
        assert result == mock_module_node

@patch("parso.grammar.try_to_save_module", autospec=True)
@patch("parso.grammar.KnownContentFileIO", autospec=True)
def test_parse_diff_cache_change_detected(mock_known_content_fileio, mock_save):
    """Tests diff_cache when content changes (should parse and save new node)."""
    grammar = setup_grammar()
    
    # Setup diff cache item: old lines != new lines
    mock_module_node = Mock(spec=NodeOrLeaf)
    mock_cache_item = Mock()
    mock_cache_item.node = mock_module_node
    mock_cache_item.lines = ["old_line1", "old_line2"]
    
    # Mock parser_cache lookup
    with patch("parso.grammar.parser_cache", new={grammar._hashed: {Path("/test/file.py"): mock_cache_item}}):
        
        # Setup FileIO
        mock_file_io_instance = Mock(spec=FileIO)
        mock_file_io_instance.path = Path("/test/file.py")
        mock_known_content_fileio.return_value = mock_file_io_instance
        
        # Execute: New code differs from cached lines
        new_code = "new_line1\nnew_line2\n"
        
        with patch.object(grammar, '_diff_parser', Mock()) as mock_diff_parser:
            result = grammar.parse(
                code=new_code, 
                diff_cache=True
            )
            
            # Assertions
            mock_save.assert_called_once()
            # The result should be the new node returned by the diff parser/update
            assert result is not mock_module_node


def test_parse_no_file_io_when_code_provided(grammar: Grammar):
    """Tests flow when code is provided directly, bypassing FileIO setup."""
    grammar = setup_grammar()
    
    # Since code is provided, KnownContentFileIO should not be called (or its path attribute should be None)
    with patch("parso.grammar.KnownContentFileIO") as mock_known_content_fileio:
        grammar.parse(code="print('test')")
        # Ensure we didn't attempt to create a file io object via the KnownContentFileIO path
        mock_known_content_fileio.assert_not_called()
