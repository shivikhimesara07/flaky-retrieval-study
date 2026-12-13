import pytest
import asyncio
from pathlib import Path
from unittest.mock import patch, MagicMock
import sys

# Ensure the coo package structure is available for import
# Assuming the test file is run from the project root where 'coo' is accessible.
# We import the specific classes needed.
from coo.coo import Coo
from coo._exceptions import ScheduleError

# --- Fixture Setup ---

@pytest.fixture
def mock_coo_instance():
    """
    Provides a Coo instance, mocked to control its internal state and execution flow.
    """
    # We need to mock the internal methods that schedule calls
    # to prevent them from running real side effects or blocking the test.
    with patch.object(Coo, '_async_tasks', autospec=True) as mock_async_tasks:
        coo = Coo("mock_consumer", "mock_secret", "mock_token", "mock_secret")
        # Manually set the loop to a mock/testable event loop
        coo.loop = asyncio.new_event_loop()
        yield coo
        # Cleanup
        coo.loop.close()

@pytest.fixture(autouse=True)
def mock_path_creation():
    """
    Patch Path creation to ensure deterministic behavior during media handling checks.
    """
    with patch('coo.coo.Path', autospec=True) as MockPath:
        yield MockPath

# --- Test Cases ---

def test_schedule_basic_success(mock_coo_instance):
    """
    Test the successful execution of schedule with minimal inputs.
    """
    mock_updates = [("2024-01-01 10:00", None, "Test msg")]

    # Mock the results of the internal async task completion
    mock_future = MagicMock()
    mock_future.result.return_value = None

    # Manually patch the loop to run the mock future instantly
    with patch.object(mock_coo_instance.loop, 'run_until_complete', return_value=None) as mock_run:
        mock_coo_instance.schedule(mock_updates)

    # Assert that the core scheduling logic was called
    mock_coo_instance._async_tasks.assert_called_once_with(mock_updates)
    mock_run.assert_called_once()

def test_schedule_calls_setters_when_params_provided(mock_coo_instance):
    """
    Test that optional parameters trigger the corresponding setter methods.
    """
    mock_updates = [("2024-01-01 10:00", "template", "msg")]
    mock_coo_instance.set_global_template = MagicMock()
    mock_coo_instance.set_time_zone = MagicMock()
    mock_coo_instance.set_global_media_file = MagicMock()

    # Run with all parameters set
    mock_coo_instance.schedule(
        updates=mock_updates,
        template="Global Template",
        time_zone="Europe/London",
        media="/path/to/file.jpg"
    )

    # Assert all setters were called
    mock_coo_instance.set_global_template.assert_called_once_with("Global Template")
    mock_coo_instance.set_time_zone.assert_called_once_with("Europe/London")
    mock_coo_instance.set_global_media_file.assert_called_once_with(Path("/path/to/file.jpg"))


def test_schedule_does_not_call_setters_when_params_are_none(mock_coo_instance):
    """
    Test that optional parameters (when None) do not trigger setters.
    """
    mock_updates = [("2024-01-01 10:00", None, "msg")]
    mock_coo_instance.set_global_template = MagicMock()
    mock_coo_instance.set_time_zone = MagicMock()
    mock_coo_instance.set_global_media_file = MagicMock()

    # Run with all optional parameters as None
    mock_coo_instance.schedule(
        updates=mock_updates,
        template=None,
        time_zone=None,
        media=None
    )

    # Assert setters were NOT called
    mock_coo_instance.set_global_template.assert_not_called()
    mock_coo_instance.set_time_zone.assert_not_called()
    mock_coo_instance.set_global_media_file.assert_not_called()


# --- Input Validation Tests (Raises) ---

def test_schedule_raises_schedule_error_if_updates_not_list_of_tuples(mock_coo_instance):
    """
    Test the initial check: if updates[0] is not a tuple.
    """
    # Case 1: updates is an empty list (accessing updates[0] would raise IndexError,
    # but the logic checks the type of the first element if the list exists).
    # We test the specific type check: `if not isinstance(updates[0], tuple):`
    
    # We must ensure the list has at least one element for the check to run.
    
    # Case 2: updates contains non-tuple elements
    bad_updates = ["a string", "b", "c"]
    
    with pytest.raises(ScheduleError) as excinfo:
        mock_coo_instance.schedule(bad_updates)

    # The error message should be ScheduleError.wrongListMsg
    assert excinfo.value.args[0] == ScheduleError.wrongListMsg


def test_schedule_raises_schedule_error_if_update_tuple_too_short(mock_coo_instance):
    """
    Test the requirement that each update tuple must have 3 elements.
    """
    # 2 elements
    short_updates = [("2024-01-01 10:00", "template")]
    
    with pytest.raises(ScheduleError):
        mock_coo_instance.schedule(short_updates)

def test_schedule_raises_schedule_error_if_update_tuple_too_long(mock_coo_instance):
    """
    Test the requirement that each update tuple must have 3 elements.
    """
    # 4 elements
    long_updates = [("2024-01-01 10:00", "template", "msg", "extra")]
    
    with pytest.raises(ScheduleError):
        mock_coo_instance.schedule(long_updates)


# --- Edge Case Test (Empty Updates List) ---

def test_schedule_handles_empty_updates_list(mock_coo_instance):
    """
    Test the behavior when the updates list is empty.
    """
    # The check `if not isinstance(updates[0], tuple):` would raise IndexError here,
    # which is an unhandled exception in the original code structure, but
    # conceptually, the schedule should probably just finish without error.
    # Since the implementation relies on `updates[0]`, we must test the consequence.
    
    # Based on the provided code:
    # `if not isinstance(updates[0], tuple):` -> raises IndexError
    
    with pytest.raises(IndexError):
        mock_coo_instance.schedule([])
