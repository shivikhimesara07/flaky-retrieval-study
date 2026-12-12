import asyncio
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

# Assuming coo/coo.py structure
from coo.coo import Coo
from coo._exceptions import ScheduleError

# --- Fixtures and Setup ---

@pytest.fixture
def mock_coo_instance():
    """Provides a mock Coo instance suitable for testing scheduling."""
    # Create a basic Coo instance
    coo = Coo("mock", "mock_secret", "token", "token_secret", preview=False)
    
    # Mock the internal loop and methods that schedule relies on
    coo.loop = MagicMock(spec=asyncio.AbstractEventLoop)
    coo.set_global_template = MagicMock()
    coo.set_time_zone = MagicMock()
    coo.set_global_media_file = MagicMock()
    coo._async_tasks = MagicMock(return_value=asyncio.Future())
    
    return coo

# --- Test Cases ---

def test_schedule_raises_error_if_updates_not_tuple(mock_coo_instance):
    """Tests that ScheduleError is raised if the first element in updates is not a tuple."""
    updates = [["bad", "format", "msg"]]
    
    with pytest.raises(ScheduleError) as excinfo:
        mock_coo_instance.schedule(updates)
    
    # Verify the specific error message constant if possible, otherwise just the type
    assert hasattr(excinfo.value, 'wrongListMsg') or isinstance(excinfo.value, ScheduleError)


def test_schedule_sets_template_when_provided(mock_coo_instance):
    """Tests that the global template is set if provided."""
    template_str = "Hello $message world"
    updates = [("now", template_str, "msg")]
    
    mock_coo_instance.schedule(updates, template=template_str)
    
    mock_coo_instance.set_global_template.assert_called_once_with(template_str)


def test_schedule_sets_time_zone_when_provided(mock_coo_instance):
    """Tests that the time zone is set if provided and differs from default."""
    new_tz = "America/New_York"
    updates = [("now", None, "msg")]
    
    # Assume default coo._delay_time means self.time_zone might not be set initially, 
    # but we test the override logic.
    mock_coo_instance.time_zone = "Europe/London" # Set a baseline
    
    mock_coo_instance.schedule(updates, time_zone=new_tz)
    
    mock_coo_instance.set_time_zone.assert_called_once_with(new_tz)


def test_schedule_sets_media_file_when_provided(mock_coo_instance):
    """Tests that the global media file path is set when provided."""
    media_path_str = "./image.png"
    updates = [("now", None, "msg")]
    
    mock_coo_instance.schedule(updates, media=media_path_str)
    
    expected_path = Path(media_path_str)
    mock_coo_instance.set_global_media_file.assert_called_once_with(expected_path)


def test_schedule_calls_async_tasks_with_updates(mock_coo_instance):
    """Tests that the core async task is executed with the provided updates."""
    updates = [("2025-01-01 00:00", None, "msg")]
    
    mock_coo_instance.schedule(updates)
    
    # Assert that the internal async task was called with the correct updates
    mock_coo_instance._async_tasks.assert_called_once_with(updates)


def test_schedule_closes_event_loop(mock_coo_instance):
    """Tests that the event loop is closed after scheduling."""
    updates = [("now", None, "msg")]
    
    mock_coo_instance.schedule(updates)
    
    # Assert that run_until_complete and close were called on the loop
    mock_coo_instance.loop.run_until_complete.assert_called_once()
    mock_coo_instance.loop.close.assert_called_once()


def test_schedule_handles_no_extra_parameters(mock_coo_instance):
    """Tests schedule runs correctly when only updates are provided."""
    updates = [("now", None, "msg")]
    
    mock_coo_instance.schedule(updates)
    
    # Verify setup functions were NOT called
    mock_coo_instance.set_global_template.assert_not_called()
    mock_coo_instance.set_time_zone.assert_not_called()
    mock_coo_instance.set_global_media_file.assert_not_called()
    
    # Verify core execution still happened
    mock_coo_instance._async_tasks.assert_called_once()


def test_schedule_handles_all_parameters(mock_coo_instance):
    """Tests that all parameters are set correctly when provided."""
    updates = [("2025-01-01 00:00", None, "msg")]
    
    mock_coo_instance.schedule(
        updates, 
        time_zone="Asia/Tokyo", 
        media="./pic.jpg", 
        template="Full template $message"
    )
    
    # Assert all setup methods were called
    mock_coo_instance.set_global_template.assert_called_once_with("Full template $message")
    mock_coo_instance.set_time_zone.assert_called_once_with("Asia/Tokyo")
    
    expected_media = Path("./pic.jpg")
    mock_coo_instance.set_global_media_file.assert_called_once_with(expected_media)
    
    # Assert core execution still happened
    mock_coo_instance._async_tasks.assert_called_once()
