from pathlib import Path
import pytest
import asyncio
from unittest.mock import MagicMock, patch
from coo.coo import Coo
from coo._exceptions import ScheduleError

# --- Fixtures ---

@pytest.fixture
def mock_coo_instance():
    """Provides a Coo instance where internal methods are mocked."""
    # We mock the constructor dependency (asyncio loop)
    with patch('coo.coo.asyncio.get_event_loop', return_value=MagicMock()) as mock_get_loop:
        # Initialize Coo normally, but we will replace methods later
        coo = Coo("mock", "mock", "mock", "mock")
        
        # Mock the methods called by schedule to prevent real async execution
        coo.set_global_template = MagicMock()
        coo.set_time_zone = MagicMock()
        coo.set_global_media_file = MagicMock()
        coo._async_tasks = MagicMock()
        
        # Mock the loop behavior
        coo.loop.run_until_complete = MagicMock()
        coo.loop.close = MagicMock()
        
        return coo

# --- Tests ---

def test_schedule_basic_execution(mock_coo_instance):
    """Tests that schedule runs the core async task successfully."""
    updates = [(1, "tpl", "msg")]
    
    mock_coo_instance.schedule(updates)
    
    # Assert that the core async process was initiated and completed
    mock_coo_instance.loop.run_until_complete.assert_called_once_with(mock_coo_instance._async_tasks(updates))
    mock_coo_instance.loop.close.assert_called_once()

def test_schedule_sets_template(mock_coo_instance):
    """Tests if the global template is set when provided."""
    test_template = "A custom global template"
    updates = [(1, "tpl", "msg")]
    
    mock_coo_instance.schedule(updates, template=test_template)
    
    mock_coo_instance.set_global_template.assert_called_once_with(test_template)

def test_schedule_sets_time_zone(mock_coo_instance):
    """Tests if the time zone is set when provided."""
    test_tz = "Europe/London"
    updates = [(1, "tpl", "msg")]
    
    mock_coo_instance.schedule(updates, time_zone=test_tz)
    
    # Note: the implementation uses 'is not self.time_zone', which means it only
    # sets if the provided TZ is different from the internal state.
    # We check that the setter was called.
    mock_coo_instance.set_time_zone.assert_called_once_with(test_tz)

def test_schedule_sets_media_file(mock_coo_instance):
    """Tests if the global media file is set when provided."""
    media_path_str = "/path/to/image.jpg"
    updates = [(1, "tpl", "msg")]
    
    mock_coo_instance.schedule(updates, media=media_path_str)
    
    mock_coo_instance.set_global_media_file.assert_called_once_with(Path(media_path_str))

def test_schedule_handles_no_parameters(mock_coo_instance):
    """Tests schedule when no optional parameters (time_zone, media, template) are provided."""
    updates = [(1, "tpl", "msg")]
    
    # We assert that the setters were NOT called, as the parameters were None/default
    mock_coo_instance.schedule(updates)
    
    mock_coo_instance.set_global_template.assert_not_called()
    mock_coo_instance.set_time_zone.assert_not_called()
    mock_coo_instance.set_global_media_file.assert_not_called()

def test_schedule_raises_error_if_updates_not_a_list_of_tuples(mock_coo_instance):
    """Tests the explicit check: if updates[0] is not a tuple."""
    # Case 1: updates is empty list (raises IndexError before the check)
    with pytest.raises(IndexError):
        mock_coo_instance.schedule([])
        
    # Case 2: updates contains non-tuple element at index 0
    bad_updates = [1, "tpl", "msg"] 
    with pytest.raises(ScheduleError) as excinfo:
        mock_coo_instance.schedule(bad_updates)
    
    assert excinfo.value.args[0] == ScheduleError.wrongListMsg

# Note: The docstring mentions length checks (less or greater than 3), 
# but the provided implementation only checks the type of updates[0].
# We cannot write a test for the length check if the underlying code doesn't implement it
# before calling _async_tasks.
