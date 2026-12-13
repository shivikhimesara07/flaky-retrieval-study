import pytest
import asyncio
from pathlib import Path
from unittest.mock import MagicMock, patch
from coo.coo import Coo
from coo._exceptions import ScheduleError

@pytest.fixture
def mock_async_coo():
    """
    Fixture providing a Coo instance with mocked internal dependencies
    to test the flow of Coo.schedule without running actual async tasks.
    """
    # Create a mock for the event loop
    mock_loop = MagicMock(spec=asyncio.AbstractEventLoop)
    
    # Initialize Coo, ensuring we can control its internal state
    coo = Coo("consumer", "secret", "token", "secret")
    
    # Manually inject the mock loop
    coo.loop = mock_loop
    
    # Mock the methods that schedule calls internally
    coo.set_global_template = MagicMock()
    coo.set_time_zone = MagicMock()
    coo.set_global_media_file = MagicMock()
    coo._async_tasks = MagicMock()
    
    return coo

def test_schedule_raises_scheduleerror_if_updates_not_list_of_tuples(mock_async_coo):
    """
    Test that ScheduleError is raised if the first element of updates is not a tuple.
    """
    # Case 1: updates is empty (This case might raise IndexError before the check,
    # but assuming the caller provides at least one item to check [0])
    # We test the explicit check: `if not isinstance(updates[0], tuple):`
    
    # Case 2: First element is a string
    updates = ["bad data", "template", "message"]
    with pytest.raises(ScheduleError) as excinfo:
        mock_async_coo.schedule(updates)
    assert excinfo.value == ScheduleError.wrongListMsg

def test_schedule_calls_set_global_template_if_template_provided(mock_async_coo):
    """
    Test that set_global_template is called when a template string is provided.
    """
    updates = [("dt", None, "msg")]
    template_string = "$my_template"
    
    mock_async_coo.schedule(updates, template=template_string)
    
    mock_async_coo.set_global_template.assert_called_once_with(template_string)

def test_schedule_calls_set_time_zone_if_time_zone_is_different(mock_async_coo):
    """
    Test that set_time_zone is called when a specific time zone is provided.
    """
    updates = [("dt", None, "msg")]
    new_tz = "Europe/London"
    
    mock_async_coo.schedule(updates, time_zone=new_tz)
    
    mock_async_coo.set_time_zone.assert_called_once_with(new_tz)

def test_schedule_does_not_call_set_time_zone_if_time_zone_is_none(mock_async_coo):
    """
    Test that set_time_zone is NOT called if time_zone is None (relying on default behavior).
    """
    updates = [("dt", None, "msg")]
    
    mock_async_coo.schedule(updates, time_zone=None)
    
    mock_async_coo.set_time_zone.assert_not_called()

def test_schedule_calls_set_global_media_file_if_media_provided(mock_async_coo):
    """
    Test that set_global_media_file is called when a media path is provided.
    """
    updates = [("dt", None, "msg")]
    media_path = "path/to/file.jpg"
    
    mock_async_coo.schedule(updates, media=media_path)
    
    mock_async_coo.set_global_media_file.assert_called_once_with(Path(media_path))

def test_schedule_executes_async_tasks_and_closes_loop_on_success(mock_async_coo):
    """
    Test the successful execution path, ensuring the async tasks are run and the loop is closed.
    """
    updates = [("dt", None, "msg")]
    
    # Run the schedule method
    mock_async_coo.schedule(updates)
    
    # Assert that the internal asynchronous logic was triggered
    mock_async_coo._async_tasks.assert_called_once_with(updates)
    
    # Assert that the event loop was run and closed
    mock_async_coo.loop.run_until_complete.assert_called_once()
    mock_async_coo.loop.close.assert_called_once()
