import asyncio
from pathlib import Path
import pytest
from unittest.mock import MagicMock, patch

# Assuming these imports are available in the project environment
from coo import Coo
from coo._exceptions import ScheduleError, TweetTypeError 

@pytest.fixture
def coo_instance():
    """
    Provides a fresh Coo instance for testing.
    We need to manage its event loop manually as shown in the project's fixes.
    """
    coo = Coo("mock", "mock", "mock", "mock", preview=True)
    # Ensure the loop is fresh for each test
    coo.loop = asyncio.new_event_loop()
    yield coo
    # Clean up the loop after the test
    coo.loop.close()


def test_schedule_success_no_args(coo_instance):
    """Test basic schedule call with minimal arguments."""
    updates = [("2025-01-01 00:00", None, "Test message")]
    
    # Mock the internal async task runner to prevent actual scheduling
    with patch.object(coo_instance, '_async_tasks') as mock_async_tasks:
        coo_instance.schedule(updates)
        
        mock_async_tasks.assert_called_once_with(updates)
        # Check if the loop was run and closed
        assert coo_instance.loop.is_closed()


def test_schedule_with_time_zone(coo_instance):
    """Test setting a new time zone via the schedule method."""
    updates = [("2025-01-01 00:00", None, "Test message")]
    target_tz = "America/Los_Angeles"
    
    # Mock internal setup methods to verify they are called correctly
    with patch.object(coo_instance, 'set_time_zone') as mock_set_tz:
        coo_instance.schedule(updates, time_zone=target_tz)
        mock_set_tz.assert_called_once_with(target_tz)
        # We also verify the state change happened (assuming set_time_zone updates self.time_zone)
        assert coo_instance.time_zone == target_tz


def test_schedule_with_media(coo_instance):
    """Test setting global media path."""
    media_path = "/path/to/media.jpg"
    updates = [("2025-01-01 00:00", None, "Test message")]
    
    # Mock internal setup methods
    with patch.object(coo_instance, 'set_global_media_file') as mock_set_media:
        coo_instance.schedule(updates, media=media_path)
        
        # Check if Path conversion occurred and was passed to the setter
        mock_set_media.assert_called_once_with(Path(media_path))
        # Assuming set_global_media_file updates self.media
        assert coo_instance.media == Path(media_path)


def test_schedule_with_template(coo_instance):
    """Test setting a global template."""
    template_text = "Hello $message!"
    updates = [("2025-01-01 00:00", None, "Test message")]
    
    # Mock internal setup methods
    with patch.object(coo_instance, 'set_global_template') as mock_set_template:
        coo_instance.schedule(updates, template=template_text)
        mock_set_template.assert_called_once_with(template_text)
        # Assuming set_global_template updates self.global_template
        assert coo_instance.global_template == template_text


def test_schedule_with_all_params(coo_instance):
    """Test scheduling with time zone, media, and template simultaneously."""
    updates = [("2025-01-01 00:00", None, "Test message")]
    tz = "Europe/London"
    media_path = "photo.png"
    template_text = "My template $message"

    # Mock internal setup methods
    with patch.object(coo_instance, 'set_time_zone') as mock_set_tz, \
         patch.object(coo_instance, 'set_global_media_file') as mock_set_media, \
         patch.object(coo_instance, 'set_global_template') as mock_set_template:
        
        coo_instance.schedule(updates, time_zone=tz, media=media_path, template=template_text)

        mock_set_tz.assert_called_once_with(tz)
        mock_set_media.assert_called_once_with(Path(media_path))
        mock_set_template.assert_called_once_with(template_text)


def test_schedule_raises_scheduleerror_if_updates_not_tuple(coo_instance):
    """Test validation failure if the first element of updates is not a tuple."""
    updates = [
        "This is not a tuple",
        ("2025-01-01 00:00", None, "Test message")
    ]
    
    with pytest.raises(ScheduleError) as excinfo:
        coo_instance.schedule(updates)
        
    # Check for the specific error message provided in the code (assuming wrongListMsg is defined)
    assert ScheduleError.wrongListMsg in str(excinfo.value)


# Note: The docstring mentions checking tuple length (less or greater than 3), 
# but the implementation only shows the type check for updates[0]. 
# Since we cannot access the internal implementation of _async_tasks or the 
# full validation logic, we only test the explicit validation present in the provided code.
# If a separate test for tuple length validation exists in the original codebase, it should be added here.
