import asyncio
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

# Assuming coo is installed and available for import
from coo.coo import Coo
from coo._exceptions import ScheduleError


@pytest.fixture
def mock_coo_instance():
    """Fixture to provide a Coo instance where internal methods are mocked."""
    coo = Coo("c", "cs", "t", "ts")
    # Mock the internal methods that schedule calls
    coo.set_global_template = MagicMock()
    coo.set_time_zone = MagicMock()
    coo.set_global_media_file = MagicMock()
    coo._async_tasks = MagicMock()

    # Mock the asyncio loop methods to prevent the test from hanging
    # We need to ensure that the loop is available and callable.
    coo.loop = MagicMock()
    coo.loop.run_until_complete.return_value = None
    coo.loop.close.return_value = None

    return coo


def test_schedule_initial_validation_failure(mock_coo_instance):
    """
    Test that ScheduleError is raised if the 'updates' input is not a list of tuples.
    (Testing the check: if not isinstance(updates[0], tuple):)
    """
    # Case 1: updates is an empty list (which would fail updates[0] access, but let's test the first element)
    # Note: The code assumes updates is not empty due to updates[0] access.
    # We test the case where the element type is wrong.
    updates_bad_type = [
        "not a tuple", 
        ("date", "template", "msg")
    ]
    
    # Since we cannot easily mock the state before the crash, we rely on the actual Coo implementation
    # or assume a minimal mock setup that allows the check to happen.
    # Since the provided fixture uses the actual Coo, let's use a real instance and test the behavior.
    
    # Re-initialize a real (but unmocked) instance to test the actual raise
    real_coo = Coo("c", "cs", "t", "ts")

    with pytest.raises(ScheduleError) as excinfo:
        real_coo.schedule(updates_bad_type)

    assert excinfo.value.args[0] == ScheduleError.wrongListMsg


def test_schedule_sets_template_when_provided(mock_coo_instance):
    """
    Test that set_global_template is called when a template string is provided.
    """
    template_str = "A global template $message"
    updates = [("date", "template", "msg")]

    mock_coo_instance.schedule(updates, template=template_str)

    mock_coo_instance.set_global_template.assert_called_once_with(template_str)


def test_schedule_sets_time_zone_when_provided(mock_coo_instance):
    """
    Test that set_time_zone is called when a time_zone string is provided.
    """
    time_zone_str = "America/Los_Angeles"
    updates = [("date", "template", "msg")]

    mock_coo_instance.schedule(updates, time_zone=time_zone_str)

    mock_coo_instance.set_time_zone.assert_called_once_with(time_zone_str)


def test_schedule_sets_media_when_provided(mock_coo_instance):
    """
    Test that set_global_media_file is called when a media path is provided.
    """
    media_path_str = "./path/to/image.jpg"
    updates = [("date", "template", "msg")]

    mock_coo_instance.schedule(updates, media=media_path_str)

    # The method uses Path(media), so we check the Path object passed
    expected_path = Path(media_path_str)
    mock_coo_instance.set_global_media_file.assert_called_once_with(expected_path)


def test_schedule_calls_async_tasks_when_all_params_are_present(mock_coo_instance):
    """
    Test the successful execution path, ensuring all components are called before async execution.
    """
    updates = [("date", "template", "msg")]
    template_str = "Global template $message"
    time_zone_str = "Europe/London"
    media_path_str = "media/pic.png"

    mock_coo_instance.schedule(
        updates,
        time_zone=time_zone_str,
        media=media_path_str,
        template=template_str
    )

    # Assert setup calls happened
    mock_coo_instance.set_global_template.assert_called_once()
    mock_coo_instance.set_time_zone.assert_called_once()
    mock_coo_instance.set_global_media_file.assert_called_once()

    # Assert the final async execution steps happened
    mock_coo_instance.loop.run_until_complete.assert_called_once()
    mock_coo_instance.loop.close.assert_called_once()


def test_schedule_handles_none_inputs_gracefully(mock_coo_instance):
    """
    Test that the schedule method does not raise errors when optional parameters (media, template, time_zone) are None.
    """
    updates = [("date", "template", "msg")]
    
    # We must ensure that the internal state checks (like if time_zone is not self.time_zone)
    # don't fail when None is passed. Since we mocked the instance, we just check that no setup functions were called.
    
    # Note: In the actual Coo implementation, the check is `if time_zone is not self.time_zone:`.
    # Since `self.time_zone` is initialized internally (likely to None or 'local'), 
    # if we pass None, the condition `None is not self.time_zone` will likely be False, 
    # thus preventing the call.
    
    mock_coo_instance.schedule(updates, time_zone=None, media=None, template=None)

    # All setup functions should NOT have been called
    mock_coo_instance.set_global_template.assert_not_called()
    mock_coo_instance.set_time_zone.assert_not_called()
    mock_coo_instance.set_global_media_file.assert_not_called()
    
    # Async tasks must still be run
    mock_coo_instance.loop.run_until_complete.assert_called_once()
