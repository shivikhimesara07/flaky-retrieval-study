import pytest
from unittest.mock import MagicMock, patch
from parso import parse, load_grammar

# We need to mock load_grammar because it performs file system operations
# and network lookups (if applicable), making direct testing slow and non-deterministic.

@patch('parso.load_grammar')
def test_parse_basic(mock_load_grammar):
    """Tests basic parsing functionality without specifying a version."""
    
    # 1. Setup the mock grammar object
    mock_grammar = MagicMock()
    # Configure the mock grammar's parse method to return a known result
    mock_grammar.parse.return_value = "Parsed Result"
    
    # 2. Configure load_grammar to return our mock grammar
    mock_load_grammar.return_value = mock_grammar

    # 3. Define input data and kwargs
    code = "some code"
    kwargs = {'cache': True}

    # 4. Execute the function under test
    result = parse(code=code, **kwargs)

    # 5. Assertions
    
    # Check that load_grammar was called correctly (default version)
    mock_load_grammar.assert_called_once_with(version=None)
    
    # Check that the returned grammar's parse method was called correctly
    mock_grammar.parse.assert_called_once_with(code, cache=True)
    
    # Check the final result
    assert result == "Parsed Result"

@patch('parso.load_grammar')
def test_parse_with_version(mock_load_grammar):
    """Tests that the specified version is passed to load_grammar."""
    
    VERSION = "v1.2.3"
    
    # 1. Setup the mock grammar object
    mock_grammar = MagicMock()
    mock_grammar.parse.return_value = "Parsed Result"
    mock_load_grammar.return_value = mock_grammar

    # 2. Define input data and kwargs
    code = "some code"
    kwargs = {'version': VERSION, 'path': '/tmp/file.py'}

    # 3. Execute the function under test
    result = parse(code=code, **kwargs)

    # 4. Assertions
    
    # Check that load_grammar was called with the correct version
    mock_load_grammar.assert_called_once_with(version=VERSION)
    
    # Check that the returned grammar's parse method was called, 
    # ensuring 'version' was removed correctly by the `parse` wrapper
    mock_grammar.parse.assert_called_once_with(code, path='/tmp/file.py')
    
    assert result == "Parsed Result"

@patch('parso.load_grammar')
def test_parse_no_code_provided(mock_load_grammar):
    """Tests that parsing works when no code is provided (i.e., reading from file/path)."""
    
    # 1. Setup the mock grammar object
    mock_grammar = MagicMock()
    mock_grammar.parse.return_value = "File Result"
    mock_load_grammar.return_value = mock_grammar

    # 2. Define input data (None code, using path kwarg)
    kwargs = {'path': 'test.py', 'cache': False}

    # 3. Execute the function under test
    result = parse(code=None, **kwargs)

    # 4. Assertions
    
    # Check that the returned grammar's parse method was called with None code
    mock_grammar.parse.assert_called_once_with(None, path='test.py', cache=False)
    
    assert result == "File Result"

@patch('parso.load_grammar')
def test_parse_kwargs_pass_through(mock_load_grammar):
    """Tests that all kwargs not used internally (like version) are passed to grammar.parse."""
    
    # 1. Setup the mock grammar object
    mock_grammar = MagicMock()
    mock_grammar.parse.return_value = "Success"
    mock_load_grammar.return_value = mock_grammar

    # 2. Define extensive kwargs
    test_kwargs = {
        'version': 'v1',
        'path': 'file.py',
        'cache': True,
        'diff_cache': False,
        'timeout': 10
    }
    
    # 3. Execute the function under test
    parse(code="test", **test_kwargs)

    # 4. Assertions
    
    # Check load_grammar was called with version
    mock_load_grammar.assert_called_once_with(version='v1')
    
    # Check that all remaining kwargs were passed to the grammar's parse method
    mock_grammar.parse.assert_called_once_with(
        "test", 
        path='file.py', 
        cache=True, 
        diff_cache=False, 
        timeout=10
    )
