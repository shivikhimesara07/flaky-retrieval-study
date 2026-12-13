import logging
import pytest
from unittest.mock import MagicMock, Mock
from fparser.one.parsefortran import FortranParser

# Define a dummy AnalyzeError if it's not imported directly
class AnalyzeError(Exception):
    pass

@pytest.fixture
def mock_reader():
    """Fixture for a mock reader object."""
    mock = MagicMock()
    # Need to ensure mock has an 'id' attribute as per the constructor context
    mock.id = "test_reader_id"
    return mock

@pytest.fixture
def parser_setup(mock_reader):
    """
    Fixture to create a FortranParser instance.
    We must manually set up the required internal state since the constructor
    logic is complex and involves caching (which we bypass for focused unit testing).
    """
    parser = FortranParser(mock_reader, ignore_comments=True)
    parser.cache = {}
    parser.is_analyzed = False
    parser.block = None
    return parser

def test_analyze_when_already_analyzed(parser_setup):
    """
    Test case 1: If is_analyzed is True, analyze should return immediately.
    """
    parser = parser_setup
    parser.is_analyzed = True
    
    # We ensure the block is set up so we can verify it wasn't called
    parser.block = MagicMock() 
    
    result = parser.analyze()
    
    # Check that the block's analyze method was never called
    parser.block.analyze.assert_not_called()
    # The method is designed to return None implicitly, so we just check the side effect
    assert parser.is_analyzed is True

def test_analyze_when_block_is_none(parser_setup, caplog):
    """
    Test case 2: If block is None, analyze should log and return without calling block.analyze().
    """
    parser = parser_setup
    parser.block = None
    
    # Set up logging capture
    with caplog.at_level(logging.INFO) as log:
        result = parser.analyze()
        
        # Check that the expected log message occurred
        assert "Nothing to analyze." in [record.message for record in log.records]
        
        # Check that is_analyzed remains False
        assert parser.is_analyzed is False
        assert result is None

def test_analyze_successful_analysis(parser_setup):
    """
    Test case 3: If block exists and analyzes successfully, it should call block.analyze() 
    and set is_analyzed to True.
    """
    parser = parser_setup
    mock_block = MagicMock()
    parser.block = mock_block
    
    result = parser.analyze()
    
    # Check that the block was analyzed
    mock_block.analyze.assert_called_once()
    
    # Check that the state was updated
    assert parser.is_analyzed is True
    assert result is None

def test_analyze_analysis_failure_is_handled(parser_setup):
    """
    Test case 4: If block.analyze() raises AnalyzeError, the exception should be caught, 
    and is_analyzed should still be set to True.
    """
    parser = parser_setup
    mock_block = MagicMock()
    
    # Configure the mock block to raise the specific error
    mock_block.analyze.side_effect = AnalyzeError("Analysis failed.")
    
    parser.block = mock_block
    
    # The method should execute without crashing
    result = parser.analyze()
    
    # Check that the analysis method was attempted
    mock_block.analyze.assert_called_once()
    
    # Crucial check based on the implementation: even on failure, it sets is_analyzed = True
    assert parser.is_analyzed is True
    assert result is None

# Optional: Test the initial state management (though outside the scope of 'analyze', 
# it helps ensure the prerequisites for the unit test are sound).
def test_fortran_parser_initialization(mock_reader):
    """Test the constructor's basic state setting."""
    
    # Test case where caching doesn't happen
    parser = FortranParser(mock_reader)
    
    # Check initial state
    assert parser.block is None
    assert parser.is_analyzed is False
    assert parser.ignore_comments is True
    # Check cache usage (it should have been added)
    assert parser.id in parser.cache
