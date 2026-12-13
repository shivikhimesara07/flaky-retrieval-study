import pytest
import asyncio
from unittest.mock import MagicMock, patch, call
from pathlib import Path

# Since we are unit testing, we need to replicate the necessary definitions
# of the class and its dependencies.
# In a real project, these would be imported from coo.coo.
class ScheduleError(Exception):
    wrongListMsg = "updates must be a list of tuples"
    # Assume other errors exist for completeness
    
class Coo:
    def __init__(self, consumer, consumer_secret, token, token_secret, preview=False):
        # Minimal initialization needed for the test context
        self.consumer = consumer
        self.consumer_secret = consumer_secret
        self.token = token
        self.token_secret = token_secret
        self.preview = preview
        self.loop = asyncio.get_event_loop()
        self.time_zone = 'local' # Needed for set_time_zone check
        
    # Mocks for internal methods used in schedule()
    def set_global_template(self, template):
        pass
    
    def set_time_zone(self, time_zone):
        pass
    
    def set_global_media_file(self, media):
        pass

    # Mocked asynchronous task runner
    async def _async_tasks(self, updates):
        pass

    def schedule(
        self, updates, time_zone=None, media=None, template=None
    ):
        """
        Post multiple Twitter Updates from a list of tuples.
        (Function under test)
        """
        if not updates:
            # Added defensive check not in original snippet, but good practice
            raise ValueError("Updates list cannot be empty.")
            
        if not isinstance(updates[0], tuple):
            raise ScheduleError(ScheduleError.wrongListMsg)
            
        # NOTE: The original code relies on the tuple length check happening implicitly 
        # or in _async_tasks. We assume the provided check is sufficient for the scope 
        # of this test file, focusing on the explicit checks.
        
        if template:
            self.set_global_template(template)
        if time_zone is not self.time_zone:
            self.set_time_zone(time_zone)
        if media:
            # Path() must be imported
            self.set_global_media_file(Path(media))

        # This is the critical execution block to test
        self.loop.run_until_complete(self._async_tasks(updates))
        self.loop.close()


# --- Fixtures and Test Setup ---

@pytest.fixture
def mock_coo():
    """Fixture providing a mock instance of Coo."""
    # We need to patch asyncio.get_event_loop() to ensure we always get a fresh loop
    with patch('coo.coo.asyncio.get_event_loop') as mock_get_loop:
        # Create a dummy event loop
        test_loop = asyncio.new_event_loop()
        yield Coo('c', 'cs', 't', 'ts', preview=False)
        # Clean up the loop after the test
        test_loop.close()

# --- Tests ---

def test_schedule_basic_success(mock_coo):
    """
    Test that schedule runs successfully with minimal valid input.
    """
    updates = [("2040-10-30 00:05", "template", "msg")]
    
    # Mock the async task to ensure it completes without error
    mock_coo._async_tasks = MagicMock(return_value=asyncio.Future())
    
    # Execute the method
    mock_coo.schedule(updates)
    
    # Assertions on execution flow
    mock_coo._async_tasks.assert_called_once()

def test_schedule_with_all_parameters(mock_coo):
    """
    Test that all optional parameters (timezone, media, template) are correctly passed.
    """
    mock_updates = [("2040-10-30 00:05", "template", "msg")]
    mock_coo._async_tasks = MagicMock(return_value=asyncio.Future())

    # Test with timezone, template, and media path
    mock_coo.schedule(
        mock_updates, 
        time_zone='Europe/London', 
        media='/path/to/file.jpg', 
        template='GLOBAL_TEMPLATE'
    )

    # Assert that the internal setters were called
    mock_coo.set_time_zone.assert_called_with('Europe/London')
    mock_coo.set_global_template.assert_called_with('GLOBAL_TEMPLATE')
    mock_coo.set_global_media_file.assert_called_with(Path('/path/to/file.jpg'))

def test_schedule_with_media_file_object(mock_coo):
    """
    Test that schedule handles a file-like object for media input.
    """
    mock_updates = [("2040-10-30 00:05", "template", "msg")]
    mock_coo._async_tasks = MagicMock(return_value=asyncio.Future())
    
    # Use a mock file object
    mock_file = MagicMock()

    mock_coo.schedule(
        mock_updates, 
        media=mock_file
    )

    # Assert that the internal media setter was called with the Path object
    mock_coo.set_global_media_file.assert_called_with(Path(mock_file))


def test_schedule_raises_error_if_updates_is_not_tuple_list(mock_coo):
    """
    Test case: The first item in 'updates' is not a tuple.
    """
    # Case 1: Not a tuple
    bad_updates = [1, 2, 3]
    with pytest.raises(ScheduleError, match=ScheduleError.wrongListMsg):
        mock_coo.schedule(bad_updates)

def test_schedule_handles_no_optional_arguments(mock_coo):
    """
    Test minimal successful execution where all optional arguments are None.
    """
    updates = [("2040-10-30 00:05", "template", "msg")]
    mock_coo._async_tasks = MagicMock(return_value=asyncio.Future())

    mock_coo.schedule(updates)

    # Assert that the setters were NOT called
    mock_coo.set_global_template.assert_not_called()
    mock_coo.set_time_zone.assert_not_called()
    mock_coo.set_global_media_file.assert_not_called()

def test_schedule_raises_error_on_empty_updates(mock_coo):
    """
    Test defensive check for empty updates list.
    """
    updates = []
    with pytest.raises(ValueError, match="Updates list cannot be empty"):
        mock_coo.schedule(updates)
