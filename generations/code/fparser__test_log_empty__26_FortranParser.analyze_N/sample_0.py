import pytest
from unittest.mock import MagicMock
import logging

# Assume AnalyzeError is defined somewhere accessible, we define a placeholder here
class AnalyzeError(Exception):
    pass

# Import the class under test
from fparser.one.parsefortran import FortranParser

# We need a mock reader to initialize the parser
class MockReader:
    def __init__(self, reader_id):
        self.id = reader_id

# Setup fixture for a base parser instance
@pytest.fixture
def mock_parser_instance():
    # We need a reader that doesn't trigger the caching logic in __init__
    # (which requires a cache, which we will initialize manually if needed)
    reader = MockReader("test_reader")
    # Initialize FortranParser. We must manually handle the cache setup if we want
    # to test the 'already analyzed' path, but for most tests, we focus on the attributes.
    parser = FortranParser(reader)
    
    # Manually set the required attributes for testing the analyze method flow
    parser.is_analyzed = False
    parser.cache = {} # Ensure cache is clean for this test
    
    return parser

def test_analyze_when_already_analyzed(mock_parser_instance):
    """
    Tests that analyze returns immediately if self.is_analyzed is True.
    """
    parser = mock_parser_instance
    parser.is_analyzed = True
    
    # Mock the block to ensure its analyze method is never called
    parser.block = MagicMock()
    
    # We expect no side effects on the block
    result = parser.analyze()
    
    # The function signature does not return a value, but we check the internal state change
    # (which should not happen)
    parser.block.analyze.assert_not_called()
    assert parser.is_analyzed is True

def test_analyze_when_block_is_none(mock_parser_instance, caplog):
    """
    Tests that analyze returns immediately if self.block is None.
    """
    parser = mock_parser_instance
    parser.block = None
    
    # Capture logging output
    with caplog.at_level(logging.INFO) as log:
        parser.analyze()
    
    # Check that the expected message was logged
    assert "Nothing to analyze." in log.messages[0]
    # State should not change
    assert parser.is_analyzed is False

def test_analyze_successful_block_analysis(mock_parser_instance):
    """
    Tests the standard successful path: calls block.analyze() and sets is_analyzed.
    """
    parser = mock_parser_instance
    
    # Setup the block mock
    mock_block = MagicMock()
    parser.block = mock_block
    
    # Perform the analysis
    parser.analyze()
    
    # Assertions:
    # 1. The block's analyze method was called
    mock_block.analyze.assert_called_once()
    # 2. The parser state was updated
    assert parser.is_analyzed is True

def test_analyze_handling_block_analysis_failure(mock_parser_instance):
    """
    Tests the error handling path: if block.analyze() raises AnalyzeError,
    it catches it and still sets is_analyzed to True.
    """
    parser = mock_parser_instance
    
    # Setup the block mock to raise the specific error
    mock_block = MagicMock()
    mock_block.analyze.side_effect = AnalyzeError("Analysis failed!")
    parser.block = mock_block
    
    # Perform the analysis
    # The method should not raise an exception itself
    parser.analyze()
    
    # Assertions:
    # 1. The block's analyze method was called
    mock_block.analyze.assert_called_once()
    # 2. The parser state was updated (even though the block failed)
    assert parser.is_analyzed is True
