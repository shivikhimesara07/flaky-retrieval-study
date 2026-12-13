import pytest
import logging
from unittest.mock import MagicMock
import fparser.one.parsefortran
from fparser.common.readfortran import FortranStringReader
from fparser.common.utils import AnalyzeError

# Since the class uses logging, we need a mechanism to test the logging calls.
@pytest.fixture
def mock_logger(mocker):
    """A fixture that replaces the logger used inside FortranParser."""
    # Get the name of the logger used in FortranParser (usually __name__)
    logger = logging.getLogger('fparser.one.parsefortran')
    
    # Replace the logger's messages list for inspection
    mock_log_messages = []
    def log_method(level, message, *args):
        mock_log_messages.append((level, message, args))
        
    # Monkey-patch the logging methods
    logger.info = mock_log_messages.append
    logger.warning = mock_log_messages.append
    logger.error = mock_log_messages.append
    logger.debug = mock_log_messages.append
    
    return mock_log_messages

def setup_parser(block_mock, is_analyzed=False, cache_mock=None):
    """Helper function to set up a FortranParser instance with controlled state."""
    
    # We need to manually construct the parser's state since we are testing the method
    # and not the constructor's cache logic.
    parser = fparser.one.parsefortran.FortranParser(
        FortranStringReader("dummy"), 
        ignore_comments=True
    )
    
    # Overwrite the internal state variables for testing purposes
    parser.block = block_mock
    parser.is_analyzed = is_analyzed
    parser.cache = cache_mock if cache_mock is not None else {}
    
    return parser

def test_analyze_not_analyzed_yet(mock_logger):
    """
    Tests the standard case: analyze runs successfully and sets is_analyzed=True.
    """
    mock_block = MagicMock()
    
    # 1. Setup the parser in the 'not analyzed' state
    parser = setup_parser(mock_block, is_analyzed=False)
    
    # 2. Run analysis
    result = parser.analyze()
    
    # 3. Assertions
    assert result is None
    mock_block.analyze.assert_called_once()
    assert parser.is_analyzed is True
    
    # Ensure no logs were generated (unless analysis was expected to log something)
    assert all(msg[0] != 'info' for msg in mock_logger)


def test_analyze_already_analyzed(mock_logger):
    """
    Tests the short-circuiting mechanism: if is_analyzed is True, it should return immediately.
    """
    mock_block = MagicMock()
    
    # 1. Setup the parser in the 'already analyzed' state
    parser = setup_parser(mock_block, is_analyzed=True)
    
    # 2. Run analysis
    result = parser.analyze()
    
    # 3. Assertions
    assert result is None
    # The block.analyze method should never be called
    mock_block.analyze.assert_not_called()
    assert parser.is_analyzed is True


def test_analyze_no_block(mock_logger):
    """
    Tests the case where self.block is None. Should log a message and return early.
    """
    # 1. Setup the parser with block=None
    parser = fparser.one.parsefortran.FortranParser(
        FortranStringReader("dummy"), 
        ignore_comments=True
    )
    parser.block = None
    parser.is_analyzed = False
    
    # 2. Run analysis
    result = parser.analyze()
    
    # 3. Assertions
    assert result is None
    # Check the logs
    info_messages = [msg for msg in mock_logger if msg[0] == 'info']
    assert len(info_messages) == 1
    assert info_messages[0][1] == 'Nothing to analyze.'


def test_analyze_block_analysis_fails(mock_logger):
    """
    Tests the resilience of analyze(): if block.analyze() raises AnalyzeError, 
    it should be caught, and is_analyzed should still be set to True.
    """
    mock_block = MagicMock()
    
    # Configure the mock block to raise the specific error
    mock_block.analyze.side_effect = AnalyzeError("Simulated analysis failure")
    
    # 1. Setup the parser in the 'not analyzed' state
    parser = setup_parser(mock_block, is_analyzed=False)
    
    # 2. Run analysis
    result = parser.analyze()
    
    # 3. Assertions
    assert result is None
    mock_block.analyze.assert_called_once()
    # Crucially, even if it failed, the parser marks itself as analyzed
    assert parser.is_analyzed is True
    
    # Ensure no unexpected logs were generated
    assert not any(msg[0] == 'error' for msg in mock_logger)
