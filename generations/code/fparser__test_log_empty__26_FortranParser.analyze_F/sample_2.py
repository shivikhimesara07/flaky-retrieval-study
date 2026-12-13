import pytest
from unittest.mock import Mock
import logging

# Assuming the structure allows direct imports of the components
from fparser.one.parsefortran import FortranParser
# We need to define AnalyzeError since it's used by the class under test
class AnalyzeError(Exception):
    pass

@pytest.fixture
def mock_block():
    """Fixture for a mock Block object."""
    return Mock()

def setup_parser(block, is_analyzed=False):
    """Helper function to set up a FortranParser instance for testing."""
    # We need a reader object, even if it's dummy, to satisfy __init__
    class DummyReader:
        id = 'dummy_id'
    
    parser = FortranParser(DummyReader())
    # Manually override the state set by __init__
    parser.block = block
    parser.is_analyzed = is_analyzed
    return parser

def test_analyze_already_analyzed(mock_block, log):
    '''
    Tests that analyze returns immediately if self.is_analyzed is True.
    '''
    # Set up the parser state to be analyzed
    parser = setup_parser(mock_block, is_analyzed=True)

    # Since it's already analyzed, block.analyze() should not be called.
    parser.analyze()

    # Assert that analyze was never called
    mock_block.analyze.assert_not_called()
    
    # Ensure no logs related to analysis completion were generated
    assert log.messages['info'] == []

def test_analyze_nothing_to_analyze(log):
    '''
    Tests that analyze logs a message and returns if self.block is None.
    '''
    # Set up the parser state where block is None
    parser = setup_parser(None, is_analyzed=False)

    # Execute the method
    parser.analyze()

    # Assert that block.analyze was not called
    assert parser.block is None
    
    # Assert the correct log message was generated
    assert log.messages['info'] == ['Nothing to analyze.']
    
    # Assert that is_analyzed remains False (since no analysis occurred)
    assert parser.is_analyzed is False

def test_analyze_success(mock_block, log):
    '''
    Tests the happy path where block.analyze() executes successfully.
    '''
    parser = setup_parser(mock_block, is_analyzed=False)

    # Execute the method
    parser.analyze()

    # Assert that block.analyze() was called
    mock_block.analyze.assert_called_once()
    
    # Assert that the state was updated
    assert parser.is_analyzed is True
    
    # Check logging (no specific success log is defined, but we check for general absence of errors)
    assert log.messages['error'] == []

def test_analyze_handles_analyzeerror(mock_block, log):
    '''
    Tests that analyze catches AnalyzeError during block.analyze() and continues.
    '''
    # Set up the mock block to raise AnalyzeError when called
    mock_block.analyze.side_effect = AnalyzeError("Simulated analysis failure")
    
    parser = setup_parser(mock_block, is_analyzed=False)

    # Execute the method
    # The method should not crash, it should catch the error.
    parser.analyze()

    # Assert that block.analyze() was called
    mock_block.analyze.assert_called_once()
    
    # Assert that even though the analysis failed, the state is marked as analyzed
    # (as per the current implementation which catches and passes)
    assert parser.is_analyzed is True
    
    # Ensure no exceptions escaped the method
    assert log.messages['error'] == []
