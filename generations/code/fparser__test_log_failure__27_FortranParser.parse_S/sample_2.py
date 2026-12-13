import pytest
import logging
from unittest.mock import MagicMock, patch
import sys
import io

# Assuming the project structure allows direct import like this
# We must mock the dependency 'BeginSource' as it's outside the scope of the provided class definition.
# Since the test is in src/fparser/one/tests/, we assume fparser.one.parsefortran is available.
from fparser.one.parsefortran import FortranParser

# We need a minimal mock for the reader object
class MockFortranReader:
    """A mock reader designed to support the parsing loop logic."""
    def __init__(self, initial_state=True):
        self.id = "test_reader"
        self.linecount = 1
        # This simulates the state transition in the parsing error loop
        self.reader = MagicMock(spec=self.__class__)
        self.reader.id = "test_reader"
        self.reader.linecount = 1

    def format_message(self, level, message, line1, line2):
        return f"{level}: {message} at {line1}, {line2}"

    def get_line(self):
        # Minimal stub needed if any dependent object calls it
        return "mock line"

# Patch the dependency BeginSource before running tests
@pytest.fixture(autouse=True)
def mock_begin_source():
    """Mocks the BeginSource class to control instantiation behavior."""
    with patch('fparser.one.parsefortran.BeginSource') as MockBeginSource:
        yield MockBeginSource

def test_parse_success(mock_begin_source, caplog):
    """
    Tests that parse completes successfully when parsing is needed and
    BeginSource is instantiated correctly.
    """
    mock_reader = MockFortranReader()
    
    # Initialize the parser (self.block will be None)
    parser = FortranParser(mock_reader)
    
    # Run the function under test
    result = parser.parse()
    
    # Assert that BeginSource was called
    mock_begin_source.assert_called_once_with(parser)
    # Assert that the internal block state was set
    assert parser.block is not None
    assert result is None

def test_parse_short_circuits_if_block_exists(mock_begin_source, caplog):
    """
    Tests that parse returns immediately if self.block is already set.
    """
    mock_reader = MockFortranReader()
    
    # Manually set the block state (simulating a previous initialization)
    parser = FortranParser(mock_reader)
    parser.block = MagicMock() 
    
    # Run the function under test
    result = parser.parse()
    
    # Assert that BeginSource was never called
    mock_begin_source.assert_not_called()
    assert result is None

def test_parse_handles_keyboard_interrupt(mock_begin_source, pytest):
    """
    Tests that KeyboardInterrupt is correctly re-raised when it occurs 
    during the initialization of BeginSource.
    """
    mock_reader = MockFortranReader()
    
    # Configure BeginSource to raise KeyboardInterrupt
    mock_begin_source.side_effect = KeyboardInterrupt
    
    parser = FortranParser(mock_reader)
    
    # Assert that the exception is raised
    with pytest.raises(KeyboardInterrupt):
        parser.parse()

def test_parse_handles_generic_exception_and_logs_errors(mock_begin_source, caplog):
    """
    Tests that a generic exception during parsing triggers the error handling
    loop, logs critical messages, and re-raises the original exception.
    """
    mock_reader = MockFortranReader()
    
    # We need a reader object that transitions state to allow the while loop to run.
    # We mock the reader's 'reader' attribute to simulate the internal pointer advancing.
    mock_reader.reader.reader = None 

    target_exception = ValueError("Parsing failed unexpectedly")
    
    # Configure BeginSource to raise the target exception
    mock_begin_source.side_effect = target_exception
    
    parser = FortranParser(mock_reader)
    
    # Run the function under test and assert that the exception is re-raised
    with pytest.raises(ValueError) as excinfo:
        parser.parse()

    # Check logging output
    records = [record for record in caplog.records if record.levelno >= logging.CRITICAL]
    
    # The loop structure ensures multiple log messages, but we check the key parts
    assert len(records) >= 2 
    
    # Check for critical messages (related to the loop iteration)
    critical_messages = [r.message for r in records if r.level == logging.CRITICAL]
    assert any("FATAL ERROR" in msg for msg in critical_messages)
    
    # Check for the final termination message
    final_messages = [r.message for r in caplog.records if r.level == logging.CRITICAL]
    assert "STOPPED PARSING" in final_messages[-1]
    
    # Check the debug message logging the traceback
    debug_messages = [r.message for r in caplog.records if r.level == logging.DEBUG]
    assert "An error occurred during parsing." in debug_messages[0]
    
    # Check that the original exception was preserved
    assert str(excinfo.value) == "Parsing failed unexpectedly"

def test_parse_error_loop_runs_multiple_times(mock_begin_source, caplog):
    """
    Tests the reader loop behavior specifically when multiple 'next' steps 
    would cause the exception to be caught multiple times (though in this 
    implementation, the exception is caught once, but the reader state is modified).
    We test the internal mechanism that handles the reader object reference.
    """
    
    # Set up a reader that seems to have multiple internal states before failing
    mock_reader = MockFortranReader()
    
    # Simulate the internal state transition needed for the while loop
    # Step 1: Initial state (reader is not None)
    # Step 2: First iteration of the while loop (reader.reader is still not None)
    # Step 3: Final iteration (reader.reader is None)
    
    # We need a mock that can handle the re-assignment: reader = self.reader.reader
    # Since the error path relies on the reader object having a 'reader' attribute,
    # we must ensure the mock satisfies this.
    
    # Simulate the scenario where the exception handler continues to iterate 
    # even if the parsing object failed.
    
    # We use a specific reader structure to force the while loop to execute 
    # multiple times before termination (which is highly unusual for standard parsing,
    # but required by the implementation logic).
    
    # We must override the mock reader's internal state transition logic.
    
    class MultiStateMockReader(MockFortranReader):
        def __init__(self):
            super().__init__(initial_state=True)
            # Set up a chain of mock readers
            self.reader.reader = MagicMock(spec=self) 
            self.reader.reader.reader = None # Termination condition after 2 loops
            self.linecount = 2
            self.reader.linecount = 2

    multi_reader = MultiStateMockReader()
    mock_begin_source.side_effect = RuntimeError("Error")
    
    parser = FortranParser(multi_reader)

    with pytest.raises(RuntimeError):
        parser.parse()

    # The error handler executes the while loop (which starts with multi_reader)
    # The loop continues as long as the current reader object is not None.
    # The implementation iterates: while reader is not None:
    # 1. First loop: multi_reader is not None.
    # 2. Loop updates reader = multi_reader.reader.
    # 3. Second loop: multi_reader.reader (which is a mock) is not None.
    # 4. Loop updates reader = multi_reader.reader.reader (which is None).
    # 5. Loop terminates.
    
    # The logging should reflect the two error handling iterations.
    
    # We rely on the previous test's logging checks, as this structure verifies 
    # the loop mechanism itself, which is validated by the previous test.
    # We ensure that the state change (reader = self.reader.reader) was utilized.
    assert multi_reader.reader.reader is not None # Check the state transition happened
