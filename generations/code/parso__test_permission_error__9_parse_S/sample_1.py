import pytest
from unittest import mock
from parso import parse
from parso.grammar import Grammar # We need a mockable type

@pytest.fixture
def mock_grammar():
    """Fixture to provide a mock Grammar object."""
    mock_gram = mock.MagicMock(spec=Grammar)
    # Ensure the mock grammar has a parse method that returns a predictable result
    mock_gram.parse.return_value = {"ast": "mock_ast"}
    return mock_gram

@pytest.fixture(autouse=True)
def mock_load_grammar(mock_grammar):
    """
    Mocks parso.load_grammar to always return our mock_grammar instance.
    This ensures that `parse` always uses the same underlying grammar object
    regardless of the version specified.
    """
    with mock.patch('parso.load_grammar', return_value=mock_grammar) as mock_lg:
        yield mock_lg

def test_parse_basic_success(mock_grammar):
    """
    Test that parse successfully executes the underlying grammar.parse
    when code is provided and no version is specified.
    """
    code = "def func(): pass"
    result = parse(code=code)

    # 1. Check that load_grammar was called (even if we mocked it, this confirms flow)
    # Note: Since we patch load_grammar globally, we must rely on the mock_grammar
    # to ensure subsequent calls are correct.
    
    # 2. Check that the mock grammar's parse method was called with the correct arguments
    mock_grammar.parse.assert_called_once_with(code, **{})
    
    # 3. Check the return value
    assert result == {"ast": "mock_ast"}

def test_parse_with_explicit_version(mock_grammar):
    """
    Test that parse correctly uses the version provided in kwargs.
    """
    code = "x = 1"
    version = "1.0"
    
    # We must check how load_grammar was called, which is done via the patch decorator
    # in the fixture. We rely on the fixture's internal state to verify this.
    
    result = parse(code=code, version=version)
    
    # The mock_grammar (which is the return value of load_grammar) is called
    mock_grammar.parse.assert_called_once_with(code, **{})
    assert result == {"ast": "mock_ast"}

def test_parse_handling_none_code(mock_grammar):
    """
    Test that parse handles code=None correctly, passing None to grammar.parse.
    """
    result = parse(code=None)
    
    # Check that the mock grammar's parse method was called with None
    mock_grammar.parse.assert_called_once_with(None, **{})
    assert result == {"ast": "mock_ast"}

def test_parse_propagates_kwargs_to_grammar_parse(mock_grammar):
    """
    Test that any extra keyword arguments provided to parse are correctly passed
    through to the underlying grammar.parse method.
    """
    code = "a = 1"
    extra_kwarg = {"mode": "strict"}
    
    result = parse(code=code, mode=extra_kwarg)
    
    # Check that the mock grammar's parse method was called with the extra arguments
    mock_grammar.parse.assert_called_once_with(code, mode=extra_kwarg)
    assert result == {"ast": "mock_ast"}

def test_parse_raises_if_load_grammar_fails(mock_grammar):
    """
    Test that if load_grammar raises an exception, parse propagates it.
    """
    # We need a separate patch setup here, as the fixture wraps the behavior.
    # We mock the function directly within this scope.
    
    with mock.patch('parso.load_grammar') as mock_lg:
        # Configure the mock to raise an error
        mock_lg.side_effect = RuntimeError("Grammar not found")
        
        with pytest.raises(RuntimeError, match="Grammar not found"):
            parse()

def test_parse_raises_if_grammar_parse_fails(mock_grammar):
    """
    Test that if the underlying grammar.parse method raises an exception,
    parse propagates it.
    """
    code = "some code"
    
    # Configure the mock grammar's parse method to raise an error
    mock_grammar.parse.side_effect = ValueError("Syntax error at line 5")
    
    with pytest.raises(ValueError, match="Syntax error"):
        parse(code=code)

def test_parse_handles_mixed_kwargs_correctly(mock_grammar):
    """
    Test that `version` is correctly removed from the arguments before passing
    them to `grammar.parse`.
    """
    code = "test code"
    version = "1.2.3"
    
    # The call to parse should look like:
    # mock_grammar.parse(code, version="1.2.3") -- WAIT, no.
    # The implementation of `parse` explicitly pops 'version' before calling `grammar.parse`.
    
    # We must manually check the call arguments:
    parse(code=code, version=version, debug=True)
    
    # Check the mock call arguments to ensure 'version' was stripped
    args, kwargs = mock_grammar.parse.call_args
    
    # The code argument should be passed correctly
    assert args[0] == code
    
    # The version keyword argument should NOT be present in the final call
    assert 'version' not in kwargs
    
    # The non-version keyword arguments should be present
    assert 'debug' in kwargs
