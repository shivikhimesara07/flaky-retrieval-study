import pytest
import logging
from unittest.mock import MagicMock

# We need to import the modules and classes from the project structure
# The provided context assumes these imports are valid within the project environment.
from fparser.one.parsefortran import FortranParser
from fparser.common.readfortran import FortranStringReader

# Since the implementation relies on BeginSource, we need to mock it.
# We will use pytest's monkeypatch for this.

@pytest.fixture
def mock_begin_source(monkeypatch):
    """Mocks the BeginSource class."""
    mock_bs = MagicMock()
    # We need to ensure that when we mock it, it replaces the real class
    # in the namespace where FortranParser uses it.
    # Since the source code is not provided, we assume BeginSource is available 
    # or accessible via the scope of FortranParser.
    # If BeginSource is imported within parsefortran.py, we must mock it there.
    # For simplicity, we assume it's available for mocking here.
    monkeypatch.setattr('fparser.one.parsefortran.BeginSource', mock_bs)
    return mock_bs

def test_parse_success(log, mock_begin_source):
    """
    Tests that parsing succeeds when BeginSource executes without error.
    """
    # Arrange
    reader = FortranStringReader('')
    unit_under_test = FortranParser(reader)
    
    # Mock BeginSource to return a successful block object
    mock_block = MagicMock()
    mock_begin_source.return_value = mock_block

    # Act
    unit_under_test.parse()

    # Assert
    # 1. BeginSource was called
    mock_begin_source.assert_called_once_with(unit_under_test)
    # 2. The block was successfully assigned
    assert unit_under_test.block is not None
    # 3. No critical errors should be logged
    assert log.messages['critical'] == []


def test_parse_idempotency(log, mock_begin_source):
    """
    Tests that if self.block is already set, parse returns immediately.
    """
    # Arrange
    reader = FortranStringReader('')
    unit_under_test = FortranParser(reader)
    
    # Manually set the block to simulate a cached or previously parsed state
    unit_under_test.block = MagicMock()

    # Act
    unit_under_test.parse()

    # Assert
    # BeginSource should never have been called
    mock_begin_source.assert_not_called()
    # No logging should occur
    assert log.messages == {}


def test_parse_keyboard_interrupt(log, mock_begin_source):
    """
    Tests that KeyboardInterrupt is raised and propagated correctly.
    """
    # Arrange
    reader = FortranStringReader('')
    unit_under_test = FortranParser(reader)

    # Mock BeginSource to raise KeyboardInterrupt
    mock_begin_source.side_effect = KeyboardInterrupt

    # Act & Assert
    with pytest.raises(KeyboardInterrupt):
        unit_under_test.parse()
    
    # Assert no logging related to general exceptions occurred
    assert log.messages['critical'] == []
    assert log.messages['debug'] == []


def test_parse_general_exception_with_reader_messages(log, mock_begin_source):
    """
    Tests the failure path when BeginSource raises a generic Exception,
    ensuring fatal errors are logged and the original exception is re-raised.
    """
    # Arrange
    reader = FortranStringReader('')
    
    # Setup the mock reader chain to simulate iteration
    # We need a chain of objects where each object has a 'reader' attribute
    # pointing to the next mock reader, ending in None.
    
    mock_reader_1 = MagicMock()
    mock_reader_2 = MagicMock()
    mock_reader_3 = None # The end of the chain

    # Setup the chain: Reader 1 -> Reader 2 -> None
    mock_reader_1.reader = mock_reader_2
    mock_reader_2.reader = mock_reader_3
    
    # Setup the reader to return specific messages
    mock_reader_1.format_message.side_effect = ["Fatal Message 1", "Fatal Message 2"]
    mock_reader_2.format_message.side_effect = ["Fatal Message 3"]
    
    reader = MagicMock()
    reader.format_message.side_effect = lambda *args: "Fatal Message 1" # initial call
    reader.reader = mock_reader_1
    
    # Wait, the original code iterates on reader=self.reader.
    # Let's structure the reader setup exactly as required by the loop:
    # 1. Start with reader = self.reader (let's call this R0)
    # 2. R0 calls reader.format_message -> gets message 1.
    # 3. R0 = R0.reader (which is R1)
    # 4. R1 calls reader.format_message -> gets message 2.
    # 5. R1 = R1.reader (which is R2)
    # 6. R2 calls reader.format_message -> gets message 3.
    # 7. R2 = R2.reader (which is None). Loop terminates.

    R0 = MagicMock()
    R0.format_message.side_effect = ["Fatal Message 1"]
    R0.reader = R1

    R1 = MagicMock()
    R1.format_message.side_effect = ["Fatal Message 2"]
    R1.reader = R2
    
    R2 = MagicMock()
    R2.format_message.side_effect = ["Fatal Message 3"]
    R2.reader = None

    reader = R0 # This is self.reader
    
    unit_under_test = FortranParser(reader)
    
    # Mock BeginSource to raise an exception
    test_exception = Exception("Parsing Error")
    mock_begin_source.side_effect = test_exception

    # Act & Assert
    with pytest.raises(Exception) as excinfo:
        unit_under_test.parse()
    
    assert str(excinfo.value) == "Parsing Error"

    # Assert Logging
    # 1. Debug log for the error
    assert log.messages['debug'][0].startswith('An error occurred during parsing.')
    
    # 2. Critical logs for messages
    assert log.messages['critical'][0] == "Fatal Message 1"
    assert log.messages['critical'][1] == "Fatal Message 2"
    assert log.messages['critical'][2] == "Fatal Message 3"

    # 3. Critical log for stopping
    assert log.messages['critical'][3] == 'STOPPED PARSING'
    
    # Ensure no other log levels were unexpectedly used
    assert log.messages['info'] == []
    assert log.messages['warning'] == []
    assert log.messages['error'] == []
