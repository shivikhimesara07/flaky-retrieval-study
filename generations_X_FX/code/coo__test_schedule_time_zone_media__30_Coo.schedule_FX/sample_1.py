import asyncio
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

# Assuming coo._exceptions is where ScheduleError resides
from coo._exceptions import ScheduleError
# Assuming coo is the module where Coo is defined
from coo.coo import Coo

@pytest.fixture
def coo_instance():
    """Fixture providing a standard Coo instance."""
    # We use a mock loop setup, following the pattern from the provided fix
    coo = Coo("mock", "mock", "mock", "mock", preview=True)
    
    # Manually set up the loop for testing
    coo.loop = asyncio.new_event_loop()
    
    # Mock internal methods to prevent actual execution during unit testing
    coo.set_global_template = MagicMock()
    coo.set_time_zone = MagicMock()
    coo.set_global_media_file = MagicMock()
    coo._async_tasks = MagicMock(return_value=asyncio.Future())
    
    return coo

def test_schedule_successful_execution_no_args(coo_instance):
    """Tests schedule runs successfully when no optional arguments are provided."""
    updates = [("date", None, "msg")]
    
    coo_instance.schedule(updates)
    
    # Check that the necessary internal methods were called
    coo_instance.set_global_template.assert_not_called()
    coo_instance.set_time_zone.assert_not_called()
    coo_instance.set_global_media_file.assert_not_called()
    coo_instance._async_tasks.assert_called_once_with(updates)

def test_schedule_with_template(coo_instance):
    """Tests schedule correctly calls set_global_template when a template is provided."""
    template_str = "global_template_xyz"
    updates = [("date", template_str, "msg")]
    
    coo_instance.schedule(updates, template=template_str)
    
    coo_instance.set_global_template.assert_called_once_with(template_str)
    coo_instance.set_time_zone.assert_not_called()
    coo_instance.set_global_media_file.assert_not_called()

def test_schedule_with_time_zone(coo_instance):
    """Tests schedule correctly calls set_time_zone when a time zone is provided."""
    tz_str = "America/Los_Angeles"
    updates = [("date", None, "msg")]
    
    coo_instance.schedule(updates, time_zone=tz_str)
    
    coo_instance.set_global_template.assert_not_called()
    coo_instance.set_time_zone.assert_called_once_with(tz_str)
    coo_instance.set_global_media_file.assert_not_called()

def test_schedule_with_media(coo_instance):
    """Tests schedule correctly calls set_global_media_file when media path is provided."""
    media_path = "../media/photo.jpg"
    updates = [("date", None, "msg")]
    
    coo_instance.schedule(updates, media=media_path)
    
    coo_instance.set_global_template.assert_not_called()
    coo_instance.set_time_zone.assert_not_called()
    # Check that Path is used correctly
    coo_instance.set_global_media_file.assert_called_once_with(Path(media_path))

def test_schedule_with_all_parameters(coo_instance):
    """Tests schedule correctly handles all optional arguments simultaneously."""
    updates = [("date", None, "msg")]
    tz_str = "Europe/London"
    media_path = "test.png"
    template_str = "test_template"
    
    coo_instance.schedule(updates, time_zone=tz_str, media=media_path, template=template_str)
    
    # Assert that all setup methods were called exactly once with the correct arguments
    coo_instance.set_global_template.assert_called_once_with(template_str)
    coo_instance.set_time_zone.assert_called_once_with(tz_str)
    coo_instance.set_global_media_file.assert_called_once_with(Path(media_path))
    coo_instance._async_tasks.assert_called_once_with(updates)


def test_schedule_invalid_updates_list(coo_instance):
    """Tests that ScheduleError is raised if the first element of updates is not a tuple."""
    updates = ["not_a_tuple", "msg"]
    
    # We expect ScheduleError to be raised
    with pytest.raises(ScheduleError) as excinfo:
        coo_instance.schedule(updates)
    
    # Check for the specific error message (assuming ScheduleError.wrongListMsg is available)
    assert excinfo.value.args[0] == ScheduleError.wrongListMsg


def test_schedule_handles_empty_updates_list(coo_instance):
    """
    Tests behavior when updates list is empty. 
    Note: The current implementation requires updates[0], which will fail.
    We test this failure case based on the provided code logic.
    """
    updates = []
    
    # The existing code checks updates[0] immediately, leading to an IndexError
    # If the function were robust, it would handle this. Based on the current code, it fails.
    with pytest.raises(IndexError):
        coo_instance.schedule(updates)
