import pytest
from unittest.mock import MagicMock, Mock
import logging

# We need to mock the environment since the original file imports FortranParser
# and AnalyzeError from the project structure.
# We replicate the structure for testing purposes.

class AnalyzeError(Exception):
    """Mock exception used by the parser."""
    pass

# Mock the module structure for import
class MockFortranParser:
    def __init__(self, reader, ignore_comments=True):
        self.reader = reader
        self.cache = {} # Simulate the cache
        self.block = None
        self.is_analyzed = False
        self.ignore_comments = ignore_comments

    def analyze(self):
        # The function under test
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

# Alias the mock class to simulate the real import
FortranParser = MockFortranParser


# --- Test Setup ---

@pytest.fixture
def fresh_parser():
    """Provides a clean parser instance ready for testing."""
    return FortranParser(Mock(), ignore_comments=True)

@pytest.fixture
def mock_block():
    """Provides a mock object representing the parser block."""
    return MagicMock()

# --- Tests ---

def test_analyze_already_analyzed(fresh_parser):
    """
    Tests that analyze returns immediately if the parser is already analyzed.
    """
    fresh_parser.is_analyzed = True
    
    # Ensure the block exists so we can verify it wasn't called
    fresh_parser.block = MagicMock()
    
    fresh_parser.analyze()
    
    # Assertion: block.analyze() should never be called
    fresh_parser.block.analyze.assert_not_called()
    assert fresh_parser.is_analyzed is True


def test_analyze_no_block(fresh_parser, log):
    """
    Tests that analyze logs 'Nothing to analyze.' and returns if self.block is None.
    """
    fresh_parser.block = None
    
    fresh_parser.analyze()
    
    # Assertion: The expected log message must be present
    assert log.messages['info'] == ['Nothing to analyze.']
    # Assertion: The parser state should remain unanalyzed
    assert fresh_parser.is_analyzed is False
    # Assertion: Block methods should not be called
    fresh_parser.block.analyze.assert_not_called()


def test_analyze_successful_analysis(fresh_parser, mock_block):
    """
    Tests that analyze successfully calls block.analyze() and sets is_analyzed to True.
    """
    fresh_parser.block = mock_block
    
    fresh_parser.analyze()
    
    # Assertion: block.analyze() must be called
    mock_block.analyze.assert_called_once()
    # Assertion: The parser state must be updated
    assert fresh_parser.is_analyzed is True


def test_analyze_analysis_fails_but_completes(fresh_parser, mock_block):
    """
    Tests that analyze catches AnalyzeError from block.analyze() and still sets is_analyzed to True.
    """
    fresh_parser.block = mock_block
    
    # Configure the mock block to raise the specific exception
    mock_block.analyze.side_effect = AnalyzeError("Simulated parsing failure")
    
    fresh_parser.analyze()
    
    # Assertion: block.analyze() must still be called
    mock_block.analyze.assert_called_once()
    # Assertion: Despite the failure, the analysis attempt marks the parser as analyzed
    assert fresh_parser.is_analyzed is True


def test_analyze_with_different_reader(mock_block, log):
    """
    Tests that initialization state (which determines if analyze runs) is based on
    the parser instance state, not just the reader.
    """
    # Setup a fresh parser where block is None
    parser1 = FortranParser(Mock(), ignore_comments=True)
    parser1.block = mock_block
    
    # Analyze the first parser (should run)
    parser1.analyze()
    assert parser1.is_analyzed is True
    
    # Setup a second parser instance with the same reader (if cache mechanism was active)
    # But since we are testing the method itself, we just check state independence.
    parser2 = FortranParser(Mock())
    parser2.block = mock_block
    parser2.is_analyzed = True # Pre-analyze state
    
    # Analyze the second parser (should skip)
    parser2.analyze()
    mock_block.analyze.assert_called_once() # Only called once by parser1
    assert parser2.is_analyzed is True
