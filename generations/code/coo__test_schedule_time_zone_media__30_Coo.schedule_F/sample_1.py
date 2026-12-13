import asyncio
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch
from coo.coo import Coo
from coo._exceptions import ScheduleError

# --- Fixtures ---

@pytest.fixture
def mock_coo_instance():
    """Provides a mocked Coo instance ready for testing."""
    # Initialize Coo using mocks for external dependencies
    coo = Coo("mock_consumer", "mock_secret", "mock_token", "mock_token_secret")
    
    # Manually mock the internal state and methods that schedule relies on
    # (since the real implementation uses methods like self.set_time_zone which aren't shown)
    coo.time_zone = "local"
    coo.media = None
    coo.global_media = None
    coo.set_global_template = MagicMock()
    coo.set_time_zone = MagicMock()
    coo.set_global_media_file = MagicMock()
    coo._async_tasks = MagicMock()
    
    # Mock the loop execution to prevent tests from blocking
    coo.loop = MagicMock()
    
    return coo

# --- Tests ---

def test_schedule_calls_async_tasks_and_closes_loop(mock_coo_instance):
    """Test that schedule runs the async task and closes the loop."""
    
    # Setup valid updates
    updates = [("2024-01-01 00:00", None, "Test message")]

    # Call the method under test
    mock_coo_instance.schedule(updates)

    # Assert the execution flow
    mock_coo_instance.loop.run_until_complete.assert_called_once_with(mock_coo_instance._async_tasks(updates))
    mock_coo_instance.loop.close.assert_called_once()

def test_schedule_sets_time_zone_when_different(mock_coo_instance):
    """Test that set_time_zone is called when a different time_zone is provided."""
    
    # Ensure the mock instance starts with a known time_zone
    initial_tz = "America/New_York"
    mock_coo_instance.time_zone = initial_tz
    
    target_tz = "Europe/London"
    updates = [("2024-01-01 00:00", None, "Test message")]

    mock_coo_instance.schedule(updates, time_zone=target_tz)

    # Assert the internal state was updated via the helper method
    mock_coo_instance.set_time_zone.assert_called_once_with(target_tz)

def test_schedule_does_not_set_time_zone_if_same(mock_coo_instance):
    """Test that set_time_zone is NOT called if the provided time_zone is the current instance's default."""
    
    current_tz = "local"
    mock_coo_instance.time_zone = current_tz
    updates = [("2024-01-01 00:00", None, "Test message")]

    mock_coo_instance.schedule(updates, time_zone=current_tz)

    # Assert that the helper method was not called
    mock_coo_instance.set_time_zone.assert_not_called()

def test_schedule_sets_global_template(mock_coo_instance):
    """Test that set_global_template is called when a template is provided."""
    
    template_string = "Custom Template $message"
    updates = [("2024-01-01 00:00", None, "Test message")]

    mock_coo_instance.schedule(updates, template=template_string)

    # Assert the internal state was updated via the helper method
    mock_coo_instance.set_global_template.assert_called_once_with(template_string)

def test_schedule_does_not_set_template_if_none(mock_coo_instance):
    """Test that set_global_template is NOT called if template is None."""
    
    updates = [("2024-01-01 00:00", None, "Test message")]

    mock_coo_instance.schedule(updates, template=None)

    # Assert that the helper method was not called
    mock_coo_instance.set_global_template.assert_not_called()


def test_schedule_sets_global_media_when_provided(mock_coo_instance):
    """Test that set_global_media_file is called when media path is provided."""
    
    media_path_string = "../coo.png"
    updates = [("2024-01-01 00:00", None, "Test message")]

    mock_coo_instance.schedule(updates, media=media_path_string)

    # Assert the internal state was updated via the helper method
    mock_coo_instance.set_global_media_file.assert_called_once_with(Path(media_path_string))

def test_schedule_does_not_set_media_when_none(mock_coo_instance):
    """Test that set_global_media_file is NOT called when media is None."""
    
    updates = [("2024-01-01 00:00", None, "Test message")]

    mock_coo_instance.schedule(updates, media=None)

    # Assert that the helper method was not called
    mock_coo_instance.set_global_media_file.assert_not_called()


# --- Error Handling Tests ---

def test_schedule_raises_schedule_error_if_updates_is_not_a_list_of_tuples(mock_coo_instance):
    """Test the initial check: if updates[0] is not a tuple, ScheduleError is raised."""
    
    # Case 1: updates is not a list at all (assuming the test setup ensures updates is an iterable)
    # Since the check is `if not isinstance(updates[0], tuple):`, we must pass an iterable 
    # where the first element is not a tuple.
    
    # Case 2: updates is a list of non-tuples (e.g., list of strings)
    updates_bad = ["not_a_tuple", "item2", "item3"] 
    
    with pytest.raises(ScheduleError) as excinfo:
        mock_coo_instance.schedule(updates_bad)
    
    assert excinfo.value.wrongListMsg == ScheduleError.wrongListMsg

# Note on tuple length validation:
# The provided snippet does not contain the explicit length check (`len(update) != 3`).
# However, the docstring requires it. To test this, we would need to mock or modify the class structure.
# We rely on the existing check for list type violation as per the provided code.
