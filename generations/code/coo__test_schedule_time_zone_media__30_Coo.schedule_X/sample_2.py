import asyncio
import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path

# Assuming coo is accessible in the environment
from coo.coo import Coo
from coo._exceptions import ScheduleError

@pytest.fixture
def mock_coo_instance():
    """Provides a mocked Coo instance for testing schedule."""
    # Initialize Coo with mock credentials
    coo = Coo("mock", "mock", "mock", "mock", preview=False)
    
    # Mock internal dependencies of Coo that schedule relies on
    coo.set_global_template = MagicMock()
    coo.set_time_zone = MagicMock()
    coo.set_global_media_file = MagicMock()
    coo._async_tasks = MagicMock()
    
    # Set up a mock event loop
    coo.loop = asyncio.new_event_loop()
    
    return coo

def test_schedule_basic_execution(mock_coo_instance):
    """Tests successful scheduling with minimal arguments."""
    updates = [("datetime", "template", "update")]
    
    mock_coo_instance.schedule(updates)
    
    # Verify that the core async task runner was called
    mock_coo_instance._async_tasks.assert_called_once_with(updates)
    # Verify that no optional setup methods were called
    mock_coo_instance.set_global_template.assert_not_called()
    mock_coo_instance.set_time_zone.assert_not_called()
    mock_coo_instance.set_global_media_file.assert_not_called()

def test_schedule_with_template(mock_coo_instance):
    """Tests setting the global template."""
    updates = [("datetime", "global_template", "update")]
    template_str = "Hello $message"
    
    mock_coo_instance.schedule(updates, template=template_str)
    
    mock_coo_instance.set_global_template.assert_called_once_with(template_str)
    mock_coo_instance._async_tasks.assert_called_once_with(updates)

def test_schedule_with_time_zone(mock_coo_instance):
    """Tests setting the time zone."""
    updates = [("datetime", None, "update")]
    tz_str = "America/Los_Angeles"
    
    mock_coo_instance.schedule(updates, time_zone=tz_str)
    
    mock_coo_instance.set_time_zone.assert_called_once_with(tz_str)
    mock_coo_instance._async_tasks.assert_called_once_with(updates)

def test_schedule_with_media(mock_coo_instance):
    """Tests setting the global media file path."""
    updates = [("datetime", None, "update")]
    media_path_str = "./photo.jpg"
    
    mock_coo_instance.schedule(updates, media=media_path_str)
    
    # Note: Path(media) is used in the original method
    mock_coo_instance.set_global_media_file.assert_called_once_with(Path(media_path_str))
    mock_coo_instance._async_tasks.assert_called_once_with(updates)

def test_schedule_all_options(mock_coo_instance):
    """Tests scheduling when all optional arguments are provided."""
    updates = [("datetime", "template", "update")]
    tz_str = "Europe/London"
    media_path_str = "/data/image.png"
    template_str = "Hi $message"

    mock_coo_instance.schedule(
        updates, 
        time_zone=tz_str, 
        media=media_path_str, 
        template=template_str
    )
    
    # Assert all setup methods were called
    mock_coo_instance.set_global_template.assert_called_once_with(template_str)
    mock_coo_instance.set_time_zone.assert_called_once_with(tz_str)
    mock_coo_instance.set_global_media_file.assert_called_once_with(Path(media_path_str))
    
    # Assert execution
    mock_coo_instance._async_tasks.assert_called_once_with(updates)

def test_schedule_updates_not_tuple(mock_coo_instance):
    """Tests that ScheduleError is raised if the first element of updates is not a tuple."""
    updates_bad = ["This is not a tuple", "template", "update"]
    
    with pytest.raises(ScheduleError) as excinfo:
        mock_coo_instance.schedule(updates_bad)
        
    # We check if the specific error type ScheduleError is raised
    assert isinstance(excinfo.value, ScheduleError)
    # We could optionally check the specific error message if ScheduleError exposes it, 
    # but checking the class is sufficient for unit testing the guard clause.

def test_schedule_empty_updates(mock_coo_instance):
    """Tests behavior when updates list is empty (should fail fast due to indexing)."""
    updates_empty = []
    
    # The implementation relies on updates[0] existing.
    with pytest.raises(IndexError):
        # Index Error is raised before ScheduleError check because of updates[0]
        mock_coo_instance.schedule(updates_empty)

def test_schedule_no_changes_to_state(mock_coo_instance):
    """
    Tests that setters are not called if the provided timezone matches the
    default/current internal timezone (assuming the Coo instance has a time_zone attribute
    that we can mock/inspect, or if the provided tz is None).
    """
    # Since we can't easily mock the internal self.time_zone used by the original method,
    # we simulate a case where time_zone is None (which should skip the setter call).
    updates = [("datetime", None, "update")]
    
    mock_coo_instance.schedule(updates, time_zone=None)
    
    # Verify time_zone setter was not called
    mock_coo_instance.set_time_zone.assert_not_called()
    mock_coo_instance._async_tasks.assert_called_once_with(updates)
