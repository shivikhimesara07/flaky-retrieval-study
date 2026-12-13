import pytest
import logging
import sys
from unittest import mock

# Assume these imports work based on the project structure
from fparser.one.parsefortran import FortranParser
from fparser.common.readfortran import FortranStringReader
from fparser.common.base_classes import BeginSource # Need to mock this
# We also need a mock for the log fixture if we were running outside the project environment,
# but since we are following the project style, we assume 'log' is available.

# --- Mock Classes for controlled testing ---

class MockBeginSource:
    """A dummy class to simulate the parsing process."""
    def __init__(self, parser):
        pass

class MockReader:
    """A reader that can control the parsing failure loop."""
    def __init__(self, linecount=1):
        self.linecount = linecount
        # This attribute is what the parser checks (reader = self.reader)
        self.reader = None 

    def format_message(self, type, description, l1, l2):
        return f"{type} {description} L{l1} L{l2}"

# Patching BeginSource globally for the tests
@pytest.fixture
def mock_begin_source(monkeypatch):
    """Patches the actual BeginSource class with our mock."""
    return monkeypatch.setattr('fparser.one.parsefortran.BeginSource', MockBeginSource)


def test_parse_success(mock_begin_source, log):
    '''
    Tests the successful execution path where BeginSource completes without error.
    '''
    reader = FortranStringReader("some code")
    parser = FortranParser(reader)

    # Ensure self.block starts as None
    assert parser.block is None

    # Execute the parsing
    parser.parse()

    # Assert that the state was updated
    assert parser.block is not None
    assert parser.is_analyzed is False # Assuming BeginSource sets this to False initially


def test_parse_already_analyzed(mock_begin_source, log):
    '''
    Tests the short-circuit path where self.block is already set.
    '''
    reader = FortranStringReader("some code")
    parser = FortranParser(reader)
    
    # Manually set the state to simulate a cache hit or previous successful parse
    parser.block = object()
    parser.is_analyzed = True

    parser.parse()

    # Assert that no processing occurred (i.e., the function returned immediately)
    # We can't check internal method calls easily, but checking the state is sufficient.
    # If BeginSource were tracked, we would assert it wasn't called.
    assert parser.block is not None


def test_parse_keyboard_interrupt(mock_begin_source, log):
    '''
    Tests that KeyboardInterrupt is caught and re-raised, without logging critical failure.
    '''
    reader = FortranStringReader("some code")
    parser = FortranParser(reader)
    
    # Mock BeginSource to raise KeyboardInterrupt
    mock_begin_source.side_effect = KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        parser.parse()

    # Assert that no critical logging occurred
    assert log.messages['critical'] == []


def test_parse_general_exception_failure(mock_begin_source, log):
    '''
    Tests the path where a generic Exception is raised during parsing.
    This tests the logging and state cleanup loop.
    '''
    mock_error = Exception('Internal parsing error')
    
    # Set up a reader where the internal loop will run multiple times
    # We need reader.reader to be non-None initially, and then None eventually
    reader = MockReader(linecount=1)
    reader.reader = MockReader(linecount=2) # First loop iteration
    reader.reader.reader = None # The loop termination condition

    # Mock BeginSource to raise the generic exception
    mock_begin_source.side_effect = mock_error

    parser = FortranParser(reader)

    # The exception must be re-raised
    with pytest.raises(Exception, match="Internal parsing error"):
        parser.parse()

    # Check logging after the failure loop completes
    assert log.messages['critical'][0].startswith('FATAL ERROR')
    assert log.messages['critical'][1] == 'STOPPED PARSING'
    assert log.messages['debug'][0].startswith('An error occurred during parsing.')
