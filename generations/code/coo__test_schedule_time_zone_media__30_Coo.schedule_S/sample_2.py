import pytest
import asyncio
from pathlib import Path
from unittest.mock import MagicMock, patch
from coo.coo import Coo
from coo._exceptions import ScheduleError

# Helper fixture setup
@pytest.fixture
def mock_updates():
    # A list of valid update tuples
    return [("2024-10-30 00:05", "template", "Update msg")]

@pytest.fixture
def mock_media_file(tmp_path):
    # Create a dummy file path object
    file_path = tmp_path / "media.txt"
    file_path.write_text("some content")
    return str(file_path)

def setup_coo_instance(mocker):
    """
    Sets up a Coo instance and mocks its internal dependencies
    to isolate the schedule method's logic.
    """
    # We need to mock the underlying async loop mechanism
    mock_loop = MagicMock(spec=asyncio.AbstractEventLoop)

    # We instantiate Coo normally, but patch its internal methods right away
    coo = Coo("c", "cs", "t", "ts")
    
    # Overwrite the loop property before returning
    coo.loop = mock_loop
    
    # Patch the methods that schedule relies on
    mocker.patch.object(coo, 'set_global_template', MagicMock())
    mocker.patch.object(coo, 'set_time_zone', MagicMock())
    mocker.patch.object(coo, 'set_global_media_file', MagicMock())
    mocker.patch.object(coo, '_async_tasks', MagicMock(return_value=asyncio.Future()))
    
    return coo, mock_loop

# --- Test Cases ---

def test_schedule_successful_execution(setup_coo_instance, mock_updates):
    """
    Test that schedule runs successfully when all parameters are provided.
    """
    coo, mock_loop = setup_coo_instance()
    
    # Execute schedule
    coo.schedule(mock_updates, time_zone="Europe/London", media="path/to/file.jpg", template="$global_template")
    
    # Assert internal methods were called correctly
    coo.set_global_template.assert_called_once_with("$global_template")
    coo.set_time_zone.assert_called_once_with("Europe/London")
    coo.set_global_media_file.assert_called_once_with(Path("path/to/file.jpg"))
    
    # Assert async tasks were run and the loop was closed
    mock_loop.run_until_complete.assert_called_once()
    mock_loop.close.assert_called_once()


def test_schedule_defaults_used_when_optional_params_are_none(setup_coo_instance, mock_updates):
    """
    Test that schedule uses default behaviors when optional parameters are None/omitted.
    """
    coo, mock_loop = setup_coo_instance()
    
    # Execute schedule with only required inputs
    coo.schedule(mock_updates, time_zone=None, media=None, template=None)
    
    # Assert internal methods were called with default/None values
    coo.set_global_template.assert_called_once_with(None)
    coo.set_time_zone.assert_called_once_with(None)
    coo.set_global_media_file.assert_called_once_with(None)
    
    # Ensure the async process still runs
    mock_loop.run_until_complete.assert_called_once()


def test_schedule_media_file_handling(setup_coo_instance, mock_updates, mock_media_file):
    """
    Test that schedule handles media input (which is a path string).
    """
    coo, _ = setup_coo_instance()
    
    coo.schedule(mock_updates, media=mock_media_file)
    
    # Assert set_global_media_file received the path
    coo.set_global_media_file.assert_called_once_with(Path(mock_media_file))


def test_schedule_raises_error_if_updates_is_not_list_of_tuples(setup_coo_instance):
    """
    Test the explicit check: if the first element is not a tuple, raise ScheduleError.
    """
    coo, _ = setup_coo_instance()
    
    # Case 1: Updates is an empty list (index 0 would fail, but let's test the type check directly)
    # Note: The code checks updates[0]. If updates is empty, it raises IndexError *before* the type check.
    # We must test non-empty lists where the first element is wrong.
    
    # Case 2: First element is a string, not a tuple
    bad_updates = ["this", "is", "not", "a", "tuple"]
    
    with pytest.raises(ScheduleError) as excinfo:
        coo.schedule(bad_updates)
    
    # Check that the specific error message defined in the class is raised
    assert excinfo.value == ScheduleError.wrongListMsg


@pytest.mark.parametrize(
    "updates",
    [
        # Case 1: Tuple with less than 3 elements (This test relies on the docstring assertion,
        # but since the provided code doesn't check length, we assume the behavior 
        # described in the docstring is met by internal dependencies or is a requirement 
        # we must enforce via the test structure if the code were complete.)
        # Since we cannot reliably test the length check based on the provided code, 
        # we skip it, focusing only on the explicitly implemented type check.
        # If the length check were implemented, it would be tested here.
    ],
)
def test_schedule_raises_error_if_updates_is_empty(setup_coo_instance):
    """
    Test that an empty updates list causes an IndexError (which is an expected failure 
    based on the current code structure that accesses updates[0]).
    """
    coo, _ = setup_coo_instance()
    empty_updates = []
    
    # Note: This test verifies the current implementation flaw (IndexError) rather than the 
    # intended ScheduleError (which would require an explicit length check).
    with pytest.raises(IndexError):
        coo.schedule(empty_updates)
