import logging
import unittest.mock as mock
import time
import uuid
from datetime import datetime

# Assuming the project structure allows these imports
from thundra.plugins.log.thundra_log_handler import ThundraLogHandler
from thundra.context.execution_context_manager import ExecutionContextManager

# Helper class to simulate the ExecutionContext structure
class MockExecutionContext:
    def __init__(self, capture_log=True, span_id='test_span'):
        self.capture_log = capture_log
        self.span_id = span_id
        self.logs = []

def create_mock_log_record(levelname, levelno, name, created_time):
    """Creates a minimal mock LogRecord."""
    record = logging.LogRecord(
        name=name,
        level=levelno,
        pathname='<test>',
        lineno=1,
        msg=f"Test message at {levelname}",
        args=(),
        exc_info=None
    )
    # Manually set attributes used in the handler logic
    record.levelname = levelname
    record.levelno = levelno
    record.created = created_time
    return record

# Patching uuid.uuid4 to ensure deterministic testing if needed, 
# but for basic functionality tests, it's usually okay. 
# We will mock the handler's format method to simplify the test setup.

def test_emit_successful_capture_full_context():
    """Test log emission when context is present and capture_log is True."""
    # 1. Setup
    mock_context = MockExecutionContext(capture_log=True, span_id='12345')
    
    # We need to mock the dependency that fetches the context
    with mock.patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', return_value=mock_context) as mock_get:
        handler = ThundraLogHandler()
        
        # Mock the format method to return the expected log message
        with mock.patch.object(handler, 'format', return_value="Formatted message"):
            
            # 2. Execution
            mock_record = create_mock_log_record(
                levelname="INFO", 
                levelno=logging.INFO, 
                name="test_logger", 
                created_time=time.time()
            )
            
            handler.emit(mock_record)
            
            # 3. Assertions
            assert len(mock_context.logs) == 1
            log = mock_context.logs[0]
            
            assert log['logMessage'] == "Formatted message"
            assert log['logContextName'] == 'test_logger'
            assert log['logLevel'] == "INFO"
            # INFO level is 20. 20 / 10 = 2.
            assert log['logLevelCode'] == 2
            assert log['spanId'] == '12345'
            
            # Check timestamp format (millisecond precision)
            assert log['logTimestamp'] == int(mock_record.created * 1000)
            
            # Check ID presence
            assert 'id' in log
            assert isinstance(log['id'], str)
            
            # Check that the ID is a valid UUID (optional but good practice)
            try:
                uuid.UUID(log['id'])
            except ValueError:
                assert False, "ID is not a valid UUID"


def test_emit_successful_capture_no_context():
    """Test log emission when context is None."""
    # 1. Setup
    mock_context = None
    
    # We need to mock the dependency that fetches the context
    with mock.patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', return_value=mock_context) as mock_get:
        handler = ThundraLogHandler()
        
        # Mock the format method
        with mock.patch.object(handler, 'format', return_value="Formatted message"):
            
            # 2. Execution
            mock_record = create_mock_log_record(
                levelname="WARNING", 
                levelno=logging.WARNING, 
                name="another_logger", 
                created_time=time.time()
            )
            
            handler.emit(mock_record)
            
            # 3. Assertions
            # When context is None, logs should not be appended.
            assert len(mock_context.logs) == 0


def test_emit_no_capture_flag_prevents_logging():
    """Test log emission when context is present but capture_log is False."""
    # 1. Setup
    mock_context = MockExecutionContext(capture_log=False, span_id='12345')
    
    # We need to mock the dependency that fetches the context
    with mock.patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', return_value=mock_context) as mock_get:
        handler = ThundraLogHandler()
        
        # Mock the format method
        with mock.patch.object(handler, 'format', return_value="Formatted message"):
            
            # 2. Execution
            mock_record = create_mock_log_record(
                levelname="ERROR", 
                levelno=logging.ERROR, 
                name="test_logger", 
                created_time=time.time()
            )
            
            handler.emit(mock_record)
            
            # 3. Assertions
            # Log should NOT be appended to the internal list.
            assert len(mock_context.logs) == 0


def test_emit_various_log_levels():
    """Test that different log levels map correctly to logLevelCode."""
    
    def test_level_info():
        mock_context = MockExecutionContext(capture_log=True)
        with mock.patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', return_value=mock_context):
            handler = ThundraLogHandler()
            with mock.patch.object(handler, 'format', return_value="Info log"):
                record = create_mock_log_record("INFO", logging.INFO, "test", time.time())
                handler.emit(record)
                assert mock_context.logs[0]['logLevelCode'] == 2 # INFO = 20
    
    def test_level_warning():
        mock_context = MockExecutionContext(capture_log=True)
        with mock.patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', return_value=mock_context):
            handler = ThundraLogHandler()
            with mock.patch.object(handler, 'format', return_value="Warning log"):
                record = create_mock_log_record("WARNING", logging.WARNING, "test", time.time())
                handler.emit(record)
                assert mock_context.logs[0]['logLevelCode'] == 3 # WARNING = 30
    
    def test_level_critical():
        mock_context = MockExecutionContext(capture_log=True)
        with mock.patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager.get', return_value=mock_context):
            handler = ThundraLogHandler()
            with mock.patch.object(handler, 'format', return_value="Critical log"):
                record = create_mock_log_record("CRITICAL", logging.CRITICAL, "test", time.time())
                handler.emit(record)
                assert mock_context.logs[0]['logLevelCode'] == 5 # CRITICAL = 50

# To run these tests using pytest, they would typically be defined in functions 
# that start with 'test_'. The above functions satisfy this.
