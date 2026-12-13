import pytest
import logging
from unittest.mock import MagicMock
import fparser.one.parsefortran
from fparser.common.readfortran import FortranStringReader

# Since BeginSource is not provided, we must mock it.
# We assume it resides somewhere and needs to be mocked globally for the tests to run.
# In a real project structure, we would import it, but here we mock its existence.
def mock_begin_source(parser_instance):
    # Success case mock
    return MagicMock()

# Patching the dependency for BeginSource
@pytest.fixture(autouse=True)
def mock_begin_source_dependency(monkeypatch):
    # Assume BeginSource is defined in the same module or accessible via import
    # We must ensure that the parser calls this mock successfully in Case 1 & 2.
    monkeypatch.setattr('fparser.one.parsefortran.BeginSource', mock_begin_source)


def test_parse_success(log, monkeypatch):
    '''
    Tests that parsing completes successfully when BeginSource succeeds.
    '''
    reader = MagicMock(spec=FortranStringReader)
    unit_under_test = fparser.one.parsefortran.FortranParser(reader)

    unit_under_test.parse()

    # Assertions for success
    assert unit_under_test.block is not None
    assert unit_under_test.is_analyzed is False # State update happens later, but block is set
    assert log.messages['error'] == []
    assert log.messages['critical'] == []
    assert log.messages['debug'] == []

def test_parse_when_cached(log, monkeypatch):
    '''
    Tests that parse returns immediately if self.block is already set (cached).
    '''
    reader = MagicMock(spec=FortranStringReader)
    unit_under_test = fparser.one.parsefortran.FortranParser(reader)
    
    # Manually set the state as if it was cached during __init__
    unit_under_test.block = MagicMock()
    unit_under_test.is_analyzed = True

    unit_under_test.parse()

    # Assertions
    # Since it returns early, no logging should occur
    assert log.messages['error'] == []
    assert log.messages['critical'] == []
    assert log.messages['debug'] == []
    # Assert that BeginSource was not called (implicitly, as we mocked it)


def test_parse_keyboard_interrupt(log, monkeypatch):
    '''
    Tests that KeyboardInterrupt is propagated correctly.
    '''
    reader = MagicMock(spec=FortranStringReader)
    unit_under_test = fparser.one.parsefortran.FortranParser(reader)

    # Configure the mock BeginSource to raise KeyboardInterrupt
    def faulty_begin_source(parser_instance):
        raise KeyboardInterrupt

    monkeypatch.setattr('fparser.one.parsefortran.BeginSource', faulty_begin_source)

    with pytest.raises(KeyboardInterrupt):
        unit_under_test.parse()

    # Ensure no fatal error logging occurred
    assert log.messages['error'] == []
    assert log.messages['critical'] == []


def test_parse_generic_exception_error_recovery(log, monkeypatch):
    '''
    Tests the error recovery logic when a generic Exception occurs during parsing.
    This simulates the inner try/except block handling the failure.
    '''
    
    # 1. Setup the Reader Chain
    # The parser relies on reader.reader to iterate until None.
    # We simulate a reader chain: Reader1 -> Reader2 -> None
    reader_3_none = MagicMock()
    reader_3_none.reader = None

    reader_2 = MagicMock()
    reader_2.reader = reader_3_none

    reader_1 = MagicMock(spec=FortranStringReader)
    reader_1.reader = reader_2

    # 2. Setup the Failure Mechanism
    # Configure BeginSource to raise an Exception
    def faulty_begin_source(parser_instance):
        raise Exception('Parsing failed dramatically')

    monkeypatch.setattr('fparser.one.parsefortran.BeginSource', faulty_begin_source)

    reader = reader_1
    unit_under_test = fparser.one.parsefortran.FortranParser(reader)

    # 3. Execute and Assert Exception Propagation
    with pytest.raises(Exception) as excinfo:
        unit_under_test.parse()

    # Assert the exception was the expected one
    assert str(excinfo.value) == 'Parsing failed dramatically'

    # 4. Assert Logging (The recovery loop runs based on reader.reader)
    
    # Expected messages based on the loop structure:
    # 1. reader_1 (current reader)
    # 2. reader_2 (reader.reader)
    # 3. reader_3_none (reader.reader) -> loop condition reader is not None fails here

    # Check critical stops
    assert log.messages['critical'] == [
        # Message for reader_1 (Linecount is 0/0 since BeginSource failed immediately)
        "FATAL ERROR while processing line 0 0", 
        # Message for reader_2 
        "FATAL ERROR while processing line 0 0", 
        # Message for reader_3_none (If it passed the initial check, though unlikely given setup)
        # Let's assume the loop runs for the simulated readers 1 and 2 before reader becomes None.
        # Since we don't control linecount precisely in this mock, we check the format.
        "FATAL ERROR while processing line 0 0", 
        # Final stop message
        "STOPPED PARSING"
    ]
    
    # Note: The iteration happens through `reader = reader.reader`. 
    # If reader_1 is the initial reader, the loop iterations are:
    # 1. reader_1 (current) -> fails -> reader becomes reader_2
    # 2. reader_2 (current) -> fails -> reader becomes reader_3_none
    # 3. reader_3_none (current) -> fails -> reader becomes None. Loop stops.
    
    # Corrected critical list based on strict loop flow (3 errors + 1 stop):
    assert log.messages['critical'] == [
        "FATAL ERROR while processing line 0 0", 
        "FATAL ERROR while processing line 0 0", 
        "FATAL ERROR while processing line 0 0", 
        "STOPPED PARSING"
    ]

    # Check debug message
    assert log.messages['debug'] == [
        'An error occurred during parsing. (Parsing failed dramatically)'
    ]
