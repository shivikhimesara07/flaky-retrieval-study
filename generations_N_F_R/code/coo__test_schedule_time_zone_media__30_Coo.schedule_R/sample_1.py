import pytest
import asyncio
from pathlib import Path
from unittest.mock import MagicMock, patch

# Assuming the necessary imports based on the provided context
from coo.coo import Coo
from coo._exceptions import ScheduleError

# --- Fixtures and Mocks ---

@pytest.fixture
def mock_asyncio_loop():
    """Provides a mock event loop and ensures we can control execution."""
    loop = asyncio.new_event_loop()
    yield loop
    # Cleanup if needed, though context usually handles this

@pytest.fixture
def coo_instance(mock_asyncio_loop):
    """Creates a mock Coo instance, allowing us to control internal state."""
    # We mock the internal loop reference
    coo = Coo("mock_consumer", "mock_secret", "mock_token", "mock_token_secret")
    coo.loop = mock_asyncio_loop
    
    # Reset state before tests
    coo.time_zone = None
    coo.template = None
    coo.global_media = None
    
    return coo

# --- Test Cases ---

def test_schedule_raises_if_updates_is_empty_or_incorrect_type(coo_instance):
    """Tests that the schedule method fails if the updates list is empty or if the first element is not a tuple."""
    
    # Case 1: Empty list
    with pytest.raises(IndexError): # Schedule method implicitly relies on updates[0]
        coo_instance.schedule([], time_zone="UTC")

    # Case 2: First element is not a tuple
    bad_updates = [
        "not_a_tuple",
        ("2023-01-01", None, None)
    ]
    # The implementation checks if updates[0] is a tuple
    with pytest.raises(ScheduleError) as excinfo:
        coo_instance.schedule(bad_updates)
    
    assert excinfo.value.args[0] == ScheduleError.wrongListMsg


@patch.object(Coo, 'set_global_template')
@patch.object(Coo, 'set_time_zone')
@patch.object(Coo, 'set_global_media_file')
@patch.object(Coo, '_async_tasks')
def test_schedule_calls_setters_when_provided(mock_tasks, mock_media, mock_tz, mock_template, coo_instance):
    """Tests that schedule calls the appropriate setters when arguments are provided."""
    
    # Setup updates (minimum valid structure)
    updates = [("2023-01-01", None, None)]
    
    # Test 1: Only template provided
    coo_instance.schedule(updates, template="$template")
    mock_template.assert_called_once_with("$template")
    mock_tz.assert_not_called()
    mock_media.assert_not_called()
    
    # Reset mocks
    mock_template.reset_mock()
    mock_tz.reset_mock()
    mock_media.reset_mock()
    
    # Test 2: Only time_zone provided
    coo_instance.schedule(updates, time_zone="America/New_York")
    mock_template.assert_not_called()
    mock_tz.assert_called_once_with("America/New_York")
    mock_media.assert_not_called()

    # Reset mocks
    mock_template.reset_mock()
    mock_tz.reset_mock()
    mock_media.reset_mock()

    # Test 3: Only media provided
    media_path = "path/to/media.jpg"
    coo_instance.schedule(updates, media=media_path)
    mock_template.assert_not_called()
    mock_tz.assert_not_called()
    mock_media.assert_called_once_with(Path(media_path))

    # Test 4: All provided (Check execution flow)
    updates_full = [("2023-01-01", None, None)]
    coo_instance.schedule(updates_full, time_zone="Europe/London", media="img.png", template="$global")
    
    # Check that all setters were called
    mock_template.assert_called_once_with("$global")
    mock_tz.assert_called_once_with("Europe/London")
    mock_media.assert_called_once_with(Path("img.png"))
    
    # Check that the async tasks were executed
    mock_tasks.assert_called_once_with(updates_full)


def test_schedule_respects_existing_state(coo_instance):
    """Tests that schedule only changes state if the input parameter is different from the instance state."""
    
    # Set initial state
    coo_instance.time_zone = "UTC"
    coo_instance.template = "OLD_TEMPLATE"
    coo_instance.global_media = Path("old_img.png")
    
    updates = [("2023-01-01", None, None)]

    # Mock the setters to track calls
    with patch.object(coo_instance, 'set_time_zone') as mock_tz, \
         patch.object(coo_instance, 'set_global_template') as mock_template, \
         patch.object(coo_instance, 'set_global_media_file') as mock_media:
        
        # 1. Test no change (match)
        coo_instance.schedule(updates, time_zone="UTC")
        mock_tz.assert_not_called()
        
        # 2. Test no change (media is None)
        coo_instance.schedule(updates, media=None)
        mock_media.assert_not_called()
        
        # 3. Test no change (template is None)
        coo_instance.schedule(updates, template=None)
        mock_template.assert_not_called()
        
        # 4. Test change (new TZ)
        coo_instance.schedule(updates, time_zone="Asia/Tokyo")
        mock_tz.assert_called_once_with("Asia/Tokyo")


@patch.object(Coo, '_async_tasks')
@patch.object(Coo, 'loop')
def test_schedule_runs_async_tasks_and_closes_loop(mock_loop, mock_tasks, coo_instance):
    """Tests that the schedule method correctly executes the async tasks and closes the loop."""
    
    # Setup mock tasks to complete instantly
    mock_tasks.return_value = asyncio.Future()
    
    updates = [("2023-01-01", None, None)]
    
    # Run the schedule method
    coo_instance.schedule(updates)

    # Assertions on the loop
    mock_loop.run_until_complete.assert_called_once()
    mock_loop.close.assert_called_once()
    
    # Assert the tasks were run
    mock_tasks.assert_called_once_with(updates)
