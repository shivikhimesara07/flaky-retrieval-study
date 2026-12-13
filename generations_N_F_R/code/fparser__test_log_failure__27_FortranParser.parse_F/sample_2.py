import pytest
import logging
from unittest import mock
from typing import Any, Optional

# We need to mock dependencies since we are testing the logic flow, not the implementation details of BeginSource
# We assume the structure of the project allows us to import these components for patching.
from fparser.one.parsefortran import FortranParser
from fparser.common.readfortran import FortranStringReader

# Mock the dependency BeginSource, as its implementation is outside the scope of FortranParser.parse()
# We use a placeholder class/function to simulate the behavior.
class MockBeginSource:
    def __init__(self, parser):
        self.parser = parser
        # Simulate successful initialization
        self.success = True

# Patch the module where BeginSource would typically be defined (e.g., fparser.one.parsefortran)
# Since we don't have the full project structure, we assume we can patch the module where the class lives.
@pytest.fixture(autouse=True)
def mock_begin_source():
    """Fixture to replace BeginSource with our mock during all tests."""
    # We must patch the name used internally by FortranParser, which is likely just 'BeginSource'
    with mock.patch('fparser.one.parsefortran.BeginSource', MockBeginSource) as mock_bs:
        yield mock_bs


def test_parse_successful_completion(mock_begin_source):
    '''
    Tests that parse returns successfully if BeginSource completes without error.
    '''
    # Setup: Reader is non-failing, BeginSource is mocked to succeed
    reader = FortranStringReader('data')
    parser = FortranParser(reader)
    
    # Act
    result = parser.parse()
    
    # Assert
    assert result is None
    # Check that BeginSource was called
    mock_begin_source.assert_called_once_with(parser)


def test_parse_idempotent_check(mock_begin_source):
    '''
    Tests that parse immediately returns if self.block is already set (i.e., parsing is already done).
    '''
    reader = FortranStringReader('data')
    parser = FortranParser(reader)
    
    # Manually set self.block to simulate a cached state
    parser.block = object() 
    
    # Act
    result = parser.parse()
    
    # Assert
    assert result is None
    # Ensure BeginSource was NOT called
    mock_begin_source.assert_not_called()


def test_parse_keyboard_interrupt(mock_begin_source):
    '''
    Tests that KeyboardInterrupt raised during parsing is re-raised by parse().
    '''
    # Setup: Configure BeginSource mock to raise KeyboardInterrupt
    mock_begin_source.side_effect = KeyboardInterrupt
    reader = FortranStringReader('data')
    parser = FortranParser(reader)
    
    # Act & Assert
    with pytest.raises(KeyboardInterrupt):
        parser.parse()


def test_parse_general_exception_and_logging(log, monkeypatch):
    '''
    Tests that a general Exception during parsing leads to logging,
    iteration through the reader state, and re-raising the exception.
    '''
    # Setup: We need to simulate the reader state for the while loop.
    
    # 1. Create a mock reader that fails on the first call to 'next' (which happens inside BeginSource)
    # and then has a chainable 'reader' attribute to simulate the loop continuation/termination.
    class MockFaultyReader:
        def __init__(self):
            self.linecount = 10
            # The next call to read will trigger the exception in BeginSource
            pass 
        
        # This is what the loop relies on: reader = self.reader
        @property
        def reader(self):
            # Simulate the reader object changing state, but for testing the loop logic, 
            # we need to ensure the outer loop continues, then terminates.
            # For simplicity, we'll ensure the loop executes at least twice before the state becomes None.
            # Note: The actual parsing loop is complex. We focus on ensuring the state handling is attempted.
            return MockFaultyReader() 

    # 2. Configure BeginSource to raise a general exception
    def faulty_begin_source(parser):
        raise Exception('Fatal Parsing Error')

    # Patch BeginSource to raise the error
    with mock.patch('fparser.one.parsefortran.BeginSource', side_effect=faulty_begin_source) as mock_bs:
        
        reader = MockFaultyReader()
        parser = FortranParser(reader)
        
        # Act & Assert (The core exception must be re-raised)
        with pytest.raises(Exception, match='Fatal Parsing Error'):
            parser.parse()

    # Verification of Logging (This is the most complex part, relying on the internal loop)
    
    # The exception handler loop runs:
    # 1. Catch Exception
    # 2. while reader is not None:
    # 3. Log Fatal Error (using reader.format_message)
    # 4. reader = reader.reader
    # 5. Log Debug (An error occurred...)
    # 6. Log Critical (STOPPED PARSING)
    
    # Since we cannot perfectly control the `while reader is not None` loop termination in a simple test, 
    # we verify the critical logs that must happen regardless of how many times the loop runs.
    
    # Check for the mandatory "STOPPED PARSING" log (which is the last thing logged before re-raising)
    assert log.messages['critical'][-1] == 'STOPPED PARSING'
    
    # Check for the mandatory "An error occurred during parsing." log
    assert any(msg.startswith('An error occurred during parsing.') for msg in log.messages['debug'])
