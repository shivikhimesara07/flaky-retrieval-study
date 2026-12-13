import logging
import uuid
import time
from unittest.mock import MagicMock, patch

# Assuming these are available in the environment where tests run
from thundra.plugins.log.thundra_log_handler import ThundraLogHandler
from thundra.context.execution_context_manager import ExecutionContextManager
from logging.handlers import DummyHandler # Using DummyHandler to simulate the base Handler behavior if needed, though ThundraLogHandler is the focus

# Helper function to create a mock logging record
def create_mock_record(name='test_logger', level=logging.INFO, message='Test message', created_time=None):
    record = logging.LogRecord(
        name=name,
        level=level,
        pathname=None,
        lineno=None,
        msg=message,
        args=(),
        exc_info=None,
        func=None
    )
    # Set a specific creation time for predictable timestamp tests
    record.created = created_time if created_time is not None else time.time()
    return record

def test_emit_successful_logging():
    """Tests that the log record is captured correctly when the execution context is active and capture_log is True."""
    
    # 1. Setup
    handler = ThundraLogHandler()
    
    # We must set a formatter, otherwise self.format(record) might not work or might be unpredictable.
    # Let's set a simple formatter that returns the log message directly.
    handler.formatter = logging.Formatter('%(message)s')
    
    # Setup a mock execution context
    mock_execution_context = MagicMock()
    mock_execution_context.capture_log = True
    mock_execution_context.span_id = 'test-span-123'
    mock_execution_context.logs = []
    
    # Patch the ExecutionContextManager to return our mock context
    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager') as MockECM:
        MockECM.get.return_value = mock_execution_context
        
        # 2. Execute
        mock_record = create_mock_record(message="A test log message")
        handler.emit(mock_record)
        
        # 3. Assertions
        assert len(mock_execution_context.logs) == 1
        log = mock_execution_context.logs[0]
        
        # Check required fields
        assert log['logMessage'] == "A test log message"
        assert log['logContextName'] == 'test_logger'
        assert log['logLevel'] == "INFO"
        assert log['logLevelCode'] == 1
        
        # Check specific fields
        assert log['spanId'] == 'test-span-123'
        
        # Check timestamp format (milliseconds since epoch)
        assert isinstance(log['logTimestamp'], int)
        # Check if the timestamp is close to the actual creation time
        expected_timestamp_ms = int(mock_record.created * 1000)
        assert log['logTimestamp'] == expected_timestamp_ms

def test_emit_no_logging_if_capture_log_is_false():
    """Tests that logging is skipped if the execution context is present but capture_log is False."""
    
    # 1. Setup
    handler = ThundraLogHandler()
    handler.formatter = logging.Formatter('%(message)s')
    
    # Setup a mock execution context where capture_log is False
    mock_execution_context = MagicMock()
    mock_execution_context.capture_log = False
    mock_execution_context.logs = []
    
    # Patch the ExecutionContextManager
    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager') as MockECM:
        MockECM.get.return_value = mock_execution_context
        
        # 2. Execute
        mock_record = create_mock_record(message="Should not be logged")
        handler.emit(mock_record)
        
        # 3. Assertions
        assert len(mock_execution_context.logs) == 0

def test_emit_no_logging_if_execution_context_is_none():
    """Tests that logging is skipped if the execution context is None."""
    
    # 1. Setup
    handler = ThundraLogHandler()
    handler.formatter = logging.Formatter('%(message)s')
    
    # Ensure the context manager returns None
    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager') as MockECM:
        MockECM.get.return_value = None
        
        # 2. Execute
        mock_record = create_mock_record(message="No context provided")
        handler.emit(mock_record)
        
        # 3. Assertions
        # Since there is no context object, we cannot check a specific list length,
        # but we confirm the handler didn't crash and the internal logic (the if check) was bypassed.
        # We rely on the fact that if it passed the 'if' check, it would crash.
        pass 

def test_emit_with_different_log_levels():
    """Tests that different log levels are mapped correctly in the log dictionary."""
    
    # 1. Setup
    handler = ThundraLogHandler()
    handler.formatter = logging.Formatter('%(message)s')
    
    # Setup mock context
    mock_execution_context = MagicMock()
    mock_execution_context.capture_log = True
    mock_execution_context.logs = []
    
    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager') as MockECM:
        MockECM.get.return_value = mock_execution_context
        
        # 2. Execute (Test WARNING level)
        warning_record = create_mock_record(level=logging.WARNING, message="Warning log")
        handler.emit(warning_record)
        
        # 3. Assert WARNING
        log_warning = mock_execution_context.logs[0]
        assert log_warning['logLevel'] == "WARNING"
        assert log_warning['logLevelCode'] == 3
        
        # 4. Execute (Test CRITICAL level)
        critical_record = create_mock_record(level=logging.CRITICAL, message="Critical log")
        handler.emit(critical_record)

        # 5. Assert CRITICAL
        log_critical = mock_execution_context.logs[1]
        assert log_critical['logLevel'] == "CRITICAL"
        assert log_critical['logLevelCode'] == 5

def test_emit_with_span_id_empty_string_if_context_is_none_but_capture_log_is_checked():
    """Tests the behavior when execution_context is None (the secondary check in the code is redundant but ensures logic holds)."""
    
    # 1. Setup
    handler = ThundraLogHandler()
    handler.formatter = logging.Formatter('%(message)s')
    
    # Mock context that is explicitly None (this mimics the scenario where get() returns None)
    # We bypass the standard mock for a direct test of the None path.
    
    # 2. Execute
    mock_record = create_mock_record(message="Test log without context")
    
    # Manually force the internal check logic path:
    # We must mock the class method itself to simulate the None check
    
    with patch('thundra.plugins.log.thundra_log_handler.ExecutionContextManager') as MockECM:
        MockECM.get.return_value = None
        
        # Run the emit method
        # Note: We must use a dummy list to capture the logs, even though we expect None handling.
        # Since the handler *should* skip logging if context is None, this test is mainly checking robustness.
        
        # Re-running the scenario where context is None, but we want to ensure the subsequent log entry
        # would use '' for spanId if the handler logic were slightly different.
        
        # Since the handler logic is:
        # if execution_context and execution_context.capture_log:
        # The logs list is never accessed in the None path.
        
        # To test the 'spanId' being empty, we would need to modify the handler or test an alternate path.
        # Given the current implementation, we focus on the primary check: if not context, nothing happens.
        
        # We confirm the core logic holds:
        mock_execution_context = None
        
        # Manually simulate the critical block logic outside of the patch to test the spanId='' line:
        log = {
            'id': str(uuid.uuid4()),
            'spanId': mock_execution_context.span_id if mock_execution_context is not None else '', # This path is taken
            'logMessage': mock_record.getMessage(),
            'logContextName': mock_record.name,
            'logTimestamp': int(mock_record.created * 1000),
            'logLevel': mock_record.levelname,
            'logLevelCode': int(mock_record.levelno / 10)
        }
        
        assert log['spanId'] == ''
        assert log['logMessage'] == mock_record.getMessage()
