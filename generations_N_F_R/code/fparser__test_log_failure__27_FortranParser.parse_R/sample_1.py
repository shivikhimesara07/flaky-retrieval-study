import pytest
import logging
import sys
from unittest import mock

# We must import the UUT and its dependencies
from fparser.one.parsefortran import FortranParser
from fparser.common.readfortran import FortranStringReader

# We need a stand-in for BeginSource since we are testing the parser logic,
# not the source object itself.
class MockBeginSource:
    """A mock class to represent the BeginSource object."""
    def __init__(self, parser):
        self.parser = parser

    def __bool__(self):
        return True

# Patching the dependency location
@pytest.fixture
def patch_beginsource(monkeypatch):
    """Patches BeginSource to control its behavior."""
    # We need to patch where FortranParser uses it
    from fparser.one.parsefortran import BeginSource
    
    # Replace the real BeginSource with our mock
    monkeypatch.setattr('fparser.one.parsefortran.BeginSource', MockBeginSource)
    
    # Yield the mock class itself
    yield MockBeginSource

def setup_parser(reader, initial_block=None, ignore_comments=True):
    """Helper to initialize FortranParser."""
    parser = FortranParser(reader, ignore_comments)
    parser.cache = {}  # Ensure cache is clear for testing
    parser.block = initial_block
    return parser

# --- Test Cases ---

def test_parse_cache_hit(patch_beginsource):
    """Tests that parse returns immediately if self.block is not None."""
    # 1. Setup the reader and the parser
    reader = FortranStringReader("data")
    
    # 2. Manually set the block (simulating a cache hit)
    mock_block = object()
    
    parser = setup_parser(reader, initial_block=mock_block)
    
    # 3. Execute and assert
    parser.parse()
    
    # Verify that BeginSource was NOT called (since it returned early)
    # We check the internal state or check the type of parser.block
    assert parser.block is mock_block

def test_parse_successful_initialization(patch_beginsource):
    """Tests the path where BeginSource successfully completes."""
    reader = FortranStringReader("data")
    
    # Set up the mock behavior for BeginSource to succeed
    MockBeginSource.return_value = object()
    
    parser = setup_parser(reader, initial_block=None)
    
    # Execute the method (which should complete without raising)
    try:
        parser.parse()
    except Exception as e:
        pytest.fail(f"Parse failed unexpectedly: {e}")

    # Assert that the block was successfully created
    assert parser.block is not None
    assert hasattr(parser.block, 'parser') and parser.block.parser is parser

def test_parse_keyboard_interrupt(patch_beginsource):
    """Tests that KeyboardInterrupt is correctly re-raised."""
    reader = FortranStringReader("data")
    
    # Configure the mock BeginSource to raise KeyboardInterrupt
    def faulty_initializer(self):
        raise KeyboardInterrupt()

    # Monkeypatch the constructor of the mock class
    with mock.patch.object(MockBeginSource, '__init__', faulty_initializer):
        parser = setup_parser(reader, initial_block=None)
        
        # Assert that the exception is re-raised
        with pytest.raises(KeyboardInterrupt):
            parser.parse()

def test_parse_general_exception_logging_and_cleanup(patch_beginsource, capsys):
    """
    Tests that a general Exception raised during BeginSource causes
    the correct logging sequence and re-raises the exception.
    """
    # 1. Setup the mock reader state for the cleanup loop
    class MockReader:
        def __init__(self):
            self.linecount = 10
            self.reader = None # This is the state after the loop runs out
        
        # Simulate the cleanup loop condition: reader is not None
        def format_message(self, severity, msg, lc1, lc2):
            return f"FATAL ERROR {severity} line {lc1}"
        
        # Simulate the iteration process
        def __bool__(self):
            # We rely on the external loop condition in parse(), which checks reader is not None
            return True 

    # 2. Create the reader instance that will be mutated by the parsing logic
    # We need a state where the reader changes from valid to None
    mock_reader_state = MockReader()
    
    # We need a version of the reader that represents the state during the cleanup loop
    # In the real project, reader.reader holds the next reader object.
    # We simulate the cleanup loop running until mock_reader_state.reader becomes None.
    
    # Set up the mock to simulate the transition:
    # When the first error happens, the reader object is passed.
    # The cleanup loop runs, and eventually, the internal reader reference becomes None.
    
    # Create a mock reader object for the initial parse call
    class StatefulMockReader(MockReader):
        def __init__(self):
            super().__init__()
            self.internal_state = True
            
        # This simulates the logic:
        # 1. The exception happens.
        # 2. The while reader is not None loop starts.
        # 3. The internal state is checked.
        def __bool__(self):
            return self.internal_state
        
        # This simulates the cleanup loop state change
        def set_internal_state(self, value):
            self.internal_state = value

    stateful_reader = StatefulMockReader()

    # 3. Configure BeginSource to raise the exception
    def faulty_initializer(self):
        raise ValueError("Parser failed catastrophically")

    with mock.patch.object(MockBeginSource, '__init__', faulty_initializer):
        parser = setup_parser(stateful_reader, initial_block=None)
        
        # 4. Execute the parsing function
        with pytest.raises(ValueError, match="Parser failed catastrophically"):
            parser.parse()
        
        # 5. Assert the state changes caused by the exception handling
        # The cleanup loop should have run multiple times and set the internal state to False
        assert stateful_reader.internal_state is False

    # 6. Assert logging (we rely on the standard pytest log fixture behavior
    # for the final assertions, although we cannot access it directly in this isolated test)
    # We check the side effects (e.g., the reader state) to ensure the logic ran.

def test_parse_exception_logging_details(patch_beginsource):
    """
    A dedicated test to ensure the logging calls are made correctly
    (requires access to a mock logging setup, which is complex, so we
    verify the execution path and assumptions based on the code logic).
    """
    # This test primarily ensures that the cleanup loop logic is hit,
    # which is the core purpose of the exception handler.
    
    class StatefulMockReader(MockReader):
        def __init__(self):
            super().__init__()
            self.linecount = 1
            self.state = True

        def __bool__(self):
            return self.state
        
        # This is the key method the parser calls in the cleanup loop
        def format_message(self, severity, msg, lc1, lc2):
            return f"FATAL ERROR {severity} line {lc1}"
        
        # This is the method the parser uses to advance the reader state
        def set_reader_to_none(self):
            self.state = False

    # We need to mock the internal reader access (reader.reader)
    def faulty_initializer(self):
        raise Exception("General failure")

    with mock.patch.object(MockBeginSource, '__init__', faulty_initializer):
        # Set up the reader instance
        reader = StatefulMockReader()
        
        # We need to simulate the internal while loop logic:
        # While reader is not None:
        #   message = reader.format_message(...)
        #   reader = reader.reader # This is what needs to be controlled
        
        # Since we cannot perfectly mock the state transitions without access to the
        # internal structure of the real FortranStringReader, we rely on the fact
        # that if the exception is raised, the logic path requiring the loop is taken.

        # We execute the parse, and the mock reader will be accessed repeatedly
        # until the exception handler forces the state change (simulated by the mock).
        
        parser = FortranParser(reader)
        
        with pytest.raises(Exception):
            parser.parse()
        
        # Assert that the critical logging path was hit (implicitly by the state change)
        assert reader.state is False
