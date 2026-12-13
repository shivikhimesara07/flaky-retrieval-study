import pytest
import logging
from unittest.mock import MagicMock, call

# Import necessary components
from fparser.one.parsefortran import FortranParser
from fparser.common.utils import AnalyzeError
from fparser.common.readfortran import FortranStringReader

# Helper function to create a mock FortranParser instance
def setup_parser(block=None, is_analyzed=False):
    """
    Creates a FortranParser instance with controlled internal state.
    Note: We bypass the full constructor logic for controlled testing
    by manually setting attributes.
    """
    # We need a reader object for the constructor, even if we don't use it.
    mock_reader = MagicMock(spec=FortranStringReader)
    
    parser = FortranParser(mock_reader)
    
    # Manually set the state required for testing analyze()
    parser.block = block
    parser.is_analyzed = is_analyzed
    # Ensure cache is a dictionary if we want to be fully compliant, 
    # though it isn't used by analyze().
    parser.cache = {} 
    
    return parser

def test_analyze_idempotency():
    """
    Tests that analyze() returns immediately if the object is already analyzed.
    """
    # Setup a state where analysis has already completed successfully
    mock_block = MagicMock()
    parser = setup_parser(block=mock_block, is_analyzed=True)

    # Run the method
    parser.analyze()

    # Assert that the block's analyze method was NOT called
    mock_block.analyze.assert_not_called()
    
    # Check that the state remains analyzed
    assert parser.is_analyzed is True

def test_analyze_no_block():
    """
    Tests the case where self.block is None (e.g., before parsing completes).
    """
    # Setup a state where there is no block content
    parser = setup_parser(block=None, is_analyzed=False)
    
    # We need to check the logging behavior, which is hard to capture in a standard unit test.
    # We rely on the function path and the fact that no error is raised.
    
    # Run the method
    parser.analyze()
    
    # Assert that the state remains unanalyzed
    assert parser.is_analyzed is False

def test_analyze_successful_completion():
    """
    Tests the standard path: block exists, analysis succeeds, and is_analyzed is set to True.
    """
    # Setup a state where analysis is pending
    mock_block = MagicMock()
    # Ensure the mock block's analyze method does nothing/succeeds
    mock_block.analyze.return_value = None
    parser = setup_parser(block=mock_block, is_analyzed=False)

    # Run the method
    parser.analyze()

    # Assert that the block was successfully analyzed
    mock_block.analyze.assert_called_once()
    
    # Assert that the state was updated
    assert parser.is_analyzed is True

def test_analyze_block_analysis_failure():
    """
    Tests the error handling path: block.analyze() raises AnalyzeError, 
    but the parser handles it and sets is_analyzed=True.
    """
    # Setup a mock block that raises AnalyzeError
    mock_block = MagicMock()
    mock_block.analyze.side_effect = AnalyzeError("Mock analysis error occurred.")
    
    parser = setup_parser(block=mock_block, is_analyzed=False)

    # Run the method
    # Crucially, analyze() must NOT raise AnalyzeError itself, but catch it.
    parser.analyze()

    # Assert that the block was attempted to be analyzed
    mock_block.analyze.assert_called_once()
    
    # Assert that the parser marked the process as analyzed regardless of the error
    assert parser.is_analyzed is True
