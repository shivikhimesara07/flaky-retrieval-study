import pytest
import logging
from typing import Any

# --- Setup Mock/Helper Classes ---
# Since the test file is external to the main module structure,
# we need to redefine the necessary components or ensure they are available.

# Define a placeholder AnalyzeError class for testing purposes
class AnalyzeError(Exception):
    pass

# Define a mock Block object
class MockBlock:
    def __init__(self):
        self.analyzed_state = False

    def analyze(self):
        """The method under test calls."""
        self.analyzed_state = True
        if self.analyzed_state:
            # Simulate complex analysis logic
            pass

# Define the FortranParser class structure needed for testing
class FortranParser:
    def __init__(self, reader, ignore_comments=True):
        # Mocking the cache structure used in the real constructor
        self.cache = {}
        self.reader = reader
        self.ignore_comments = ignore_comments
        
        # Simulation of the constructor logic:
        # If self.reader.id is in self.cache, we are using a cached instance.
        # Since we are testing fresh instances, we simulate the 'else' path.
        self.block = None
        self.is_analyzed = False
        
        # Initialize a mock reader for dependency tracking
        if not hasattr(self.reader, 'id'):
             self.reader.id = 'test_reader_id'

    def analyze(self):
        '''
        Attempts to analyse the parsed Fortran.
        '''
        if self.is_analyzed:
            return
        if self.block is None:
            logging.getLogger(__name__).info('Nothing to analyze.')
            return

        try:
            self.block.analyze()
        except AnalyzeError:
            pass
        self.is_analyzed = True
        return

# --- Test Suite ---

@pytest.fixture
def setup_parser():
    """Fixture to create a basic parser instance."""
    class MockReader:
        id = 'mock_reader'
    reader = MockReader()
    parser = FortranParser(reader)
    return parser

def test_analyze_when_already_analyzed(setup_parser):
    """
    Test Case 1: The parser should return immediately if self.is_analyzed is True.
    """
    parser = setup_parser()
    
    # Manually set the state to 'analyzed'
    parser.is_analyzed = True
    
    # We cannot easily check side effects (like block.analyze() not being called) 
    # without heavy mocking, so we primarily test the state exit condition.
    # We verify that the function executes without error.
    parser.analyze()
    # Asserting that the state remains True (it should, as it is idempotent)
    assert parser.is_analyzed is True

def test_analyze_when_no_block_is_present(setup_parser, log):
    """
    Test Case 2: If self.block is None, it should log 'Nothing to analyze.' and exit.
    """
    parser = setup_parser()
    # Note: In the default setup_parser, self.block is None, so we test the intended path.
    
    parser.analyze()
    
    # Check the logging output
    assert log.messages['info'] == ['Nothing to analyze.']
    # State should remain unanalyzed
    assert parser.is_analyzed is False

def test_analyze_successful_execution(setup_parser):
    """
    Test Case 3: If self.block is present, analyze() should be called, and is_analyzed should be set to True.
    """
    parser = setup_parser()
    
    # Set up the block
    parser.block = MockBlock()
    
    # Run analysis
    parser.analyze()
    
    # Verify the block's method was executed (via side effect tracking)
    # Note: Since MockBlock is simple, we rely on its internal state being updated
    assert parser.block.analyzed_state is True
    
    # Verify the parser state changed
    assert parser.is_analyzed is True

def test_analyze_handles_analyze_error(setup_parser):
    """
    Test Case 4: If self.block.analyze() raises AnalyzeError, it should be caught, 
    and self.is_analyzed should still be set to True (as per the current implementation).
    """
    parser = setup_parser()
    
    # Set up the block to raise an error
    error_block = MockBlock()
    
    # Monkey patch the analyze method on the mock block to raise the error
    def failing_analyze():
        raise AnalyzeError("Analysis failed!")
    error_block.analyze = failing_analyze
    
    parser.block = error_block
    
    # Run analysis (this should trigger the exception and the catch block)
    parser.analyze()
    
    # Verify that the state transition to analyzed is still performed, 
    # even if the analysis failed internally.
    assert parser.is_analyzed is True
