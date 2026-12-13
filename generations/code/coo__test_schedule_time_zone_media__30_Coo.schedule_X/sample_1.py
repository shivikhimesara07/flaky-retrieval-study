import asyncio
from pathlib import Path
import pytest
from unittest.mock import MagicMock, patch
from coo.coo import Coo
from coo._exceptions import ScheduleError

# Helper fixture to create a mock Coo instance
@pytest.fixture
def mock_coo_instance():
    """
    Provides a Coo instance where internal methods are easily mockable.
    """
    # Initialize Coo with dummy credentials
    coo = Coo("mock", "mock", "mock", "mock", preview=False)
    
    # Mock the necessary internal methods that schedule relies on
    coo.set_global_template = MagicMock()
    coo.set_time_zone = MagicMock()
    coo.set_global_media_file = MagicMock()
    coo._async_tasks = MagicMock(return_value=asyncio.Future())
    
    # Ensure the loop is initialized correctly for testing the run_until_complete call
    coo.loop = asyncio.new_event_loop()
    
    return coo

def test_schedule_basic_success(mock_coo_instance):
    """
    Tests that schedule runs successfully and calls _async_tasks when no optional params are provided.
    """
    updates = [("2025-01-01 00:00", None, "test")]
    
    mock_coo_instance.schedule(updates)
    
    # Assert that configuration methods were NOT called if no arguments were passed
    mock_coo_instance.set_global_template.assert_not_called()
    mock_coo_instance.set_time_zone.assert_not_called()
    mock_coo_instance.set_global_media_file.assert_not_called()
    
    # Assert that the core async task execution was called
    mock_coo_instance._async_tasks.assert_called_once_with(updates)

def test_schedule_with_all_params(mock_coo_instance):
    """
    Tests that all configuration methods are called correctly when parameters are provided.
    """
    updates = [("2025-01-01 00:00", None, "test")]
    time_zone = "America/Los_Angeles"
    media_path = "/tmp/photo.jpg"
    template_str = "Hello $message"

    mock_coo_instance.schedule(updates, time_zone=time_zone, media=media_path, template=template_str)

    # Assert template setting
    mock_coo_instance.set_global_template.assert_called_once_with(template_str)

    # Assert time zone setting
    mock_coo_instance.set_time_zone.assert_called_once_with(time_zone)

    # Assert media setting
    mock_coo_instance.set_global_media_file.assert_called_once_with(Path(media_path))
    
    # Assert async task execution
    mock_coo_instance._async_tasks.assert_called_once_with(updates)


def test_schedule_template_only(mock_coo_instance):
    """
    Tests scheduling only with a template.
    """
    updates = [("2025-01-01 00:00", None, "test")]
    template_str = "Template test"
    
    mock_coo_instance.schedule(updates, template=template_str)
    
    mock_coo_instance.set_global_template.assert_called_once_with(template_str)
    mock_coo_instance.set_time_zone.assert_not_called()
    mock_coo_instance.set_global_media_file.assert_not_called()

def test_schedule_media_only(mock_coo_instance):
    """
    Tests scheduling only with media.
    """
    updates = [("2025-01-01 00:00", None, "test")]
    media_path = "test_media.png"
    
    mock_coo_instance.schedule(updates, media=media_path)
    
    mock_coo_instance.set_global_media_file.assert_called_once_with(Path(media_path))
    mock_coo_instance.set_global_template.assert_not_called()
    mock_coo_instance.set_time_zone.assert_not_called()

def test_schedule_time_zone_override(mock_coo_instance):
    """
    Tests that set_time_zone is called when a new time zone is provided.
    (Note: The initial Coo object might have a default time_zone, so we test the override logic.)
    """
    updates = [("2025-01-01 00:00", None, "test")]
    new_time_zone = "Europe/Berlin"
    
    # Manually set initial state to ensure the override logic runs
    mock_coo_instance.time_zone = "America/New_York" 
    
    mock_coo_instance.schedule(updates, time_zone=new_time_zone)
    
    mock_coo_instance.set_time_zone.assert_called_once_with(new_time_zone)
    mock_coo_instance.set_global_template.assert_not_called()

def test_schedule_input_validation_failure(mock_coo_instance):
    """
    Tests that ScheduleError is raised if the updates list does not start with a tuple.
    """
    # Case 1: Not a tuple
    updates_bad_1 = ["not", "a", "tuple"]
    with pytest.raises(ScheduleError) as excinfo:
        mock_coo_instance.schedule(updates_bad_1)
    # Check that the specific error code (assuming ScheduleError.wrongListMsg) is used
    assert excinfo.value.wrongListMsg is ScheduleError.wrongListMsg
    
    # Case 2: Empty list (Although the original code only checks updates[0], 
    # an empty list would raise IndexError before the explicit check, 
    # but we focus on the explicit requirement: updates[0] must be a tuple)
    updates_bad_2 = []
    with pytest.raises(IndexError):
        mock_coo_instance.schedule(updates_bad_2)


# Since the schedule function calls self.loop.run_until_complete, 
# we ensure that this execution path is tested, although the internal 
# async_tasks mock handles the actual work.
def test_schedule_event_loop_execution(mock_coo_instance):
    """
    Ensures that the loop runs until completion and is closed.
    """
    updates = [("2025-01-01 00:00", None, "test")]
    
    mock_coo_instance.schedule(updates)
    
    # Assert that loop.run_until_complete was called on the loop object
    mock_coo_instance.loop.run_until_complete.assert_called_once()
    # Assert that loop.close was called
    mock_coo_instance.loop.close.assert_called_once()
