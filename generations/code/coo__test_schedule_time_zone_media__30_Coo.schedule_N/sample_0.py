import pytest
import asyncio
from unittest.mock import MagicMock, patch, AsyncMock
from pathlib import Path
import datetime

# Assuming coo.coo is the module containing the Coo class
# and ScheduleError is defined there or imported.
from coo.coo import Coo, ScheduleError 

# Helper function to mock the necessary environment before running tests
@pytest.fixture
def mock_coo():
    """Fixture to provide a mock Coo instance."""
    # Initialize Coo with dummy credentials
    coo = Coo(
        consumer="c", 
        consumer_secret="cs", 
        token="t", 
        token_secret="ts"
    )
    
    # We must patch the internal methods that schedule relies on 
    # to prevent real execution during unit tests.
    coo.set_global_template = MagicMock()
    coo.set_time_zone = MagicMock()
    coo.set_global_media_file = MagicMock()
    coo._async_tasks = AsyncMock()
    
    return coo

def setup_updates(msg_template, msg_body):
    """Helper to create a standard update tuple."""
    return [("2040-10-30 00:05", msg_template, msg_body)]

class TestCooSchedule:
    
    @patch('coo.coo.asyncio.get_event_loop')
    @patch('coo.coo.Coo._async_tasks')
    def test_schedule_successful_execution(self, mock_async_tasks, mock_get_event_loop, mock_coo):
        """
        Test that schedule successfully executes the async task runner 
        and closes the loop when inputs are valid.
        """
        mock_event_loop = mock_get_event_loop.return_value
        
        # Set up the mock to run the async task
        mock_async_tasks.return_value = None
        
        updates = setup_updates(msg_template="template", msg_body="msg")
        
        mock_coo.schedule(updates=updates)

        # Assert that the setup methods were called
        mock_coo.set_global_template.assert_called_once()
        mock_coo.set_time_zone.assert_not_called() # Since no time_zone was provided
        mock_coo.set_global_media_file.assert_not_called()
        
        # Assert the async tasks were run and the loop was closed
        mock_event_loop.run_until_complete.assert_called_once()
        mock_event_loop.close.assert_called_once()
        mock_async_tasks.assert_called_once()


    @patch('coo.coo.asyncio.get_event_loop')
    @patch('coo.coo.Coo._async_tasks')
    def test_schedule_with_all_parameters(self, mock_async_tasks, mock_get_event_loop, mock_coo):
        """
        Test that all parameters (template, time_zone, media) are passed 
        to the internal setters.
        """
        updates = setup_updates(msg_template="global_T", msg_body="msg")
        media_path = "/path/to/media.jpg"
        
        mock_coo.schedule(
            updates=updates,
            time_zone="America/Los_Angeles",
            media=media_path,
            template="global_T"
        )
        
        # Check if setters were called with correct arguments
        mock_coo.set_global_template.assert_called_once_with("global_T")
        mock_coo.set_time_zone.assert_called_once_with("America/Los_Angeles")
        
        # Check if media path was converted and used
        # Note: The implementation uses Path(media), which is a side effect we test here
        mock_coo.set_global_media_file.assert_called_once_with(Path(media_path))


    def test_schedule_invalid_updates_type(self, mock_coo):
        """
        Test case: Updates is not a list (e.g., a string or dict).
        (Note: The current implementation checks `isinstance(updates[0], tuple)`, 
        which will raise an IndexError if `updates` is empty, or a TypeError if 
        it's not iterable. We test for the direct type check failure.)
        """
        # Case 1: updates is not a list (e.g., None)
        with pytest.raises(IndexError):
            # This tests the behavior of `updates[0]` when updates is an empty list
            mock_coo.schedule(updates=[])

        # Case 2: updates is a tuple, but we assume the initial check in the 
        # provided snippet assumes it's a list, but if it's not a list, 
        # the internal logic may fail later. 
        # Let's test the specific check provided: `if not isinstance(updates[0], tuple):`
        
        # If we pass a list of non-tuples (which is not the check, but a common failure)
        mock_coo.updates = [1, 2]
        with pytest.raises(TypeError):
             # This specifically checks the `isinstance(updates[0], tuple)` line
            mock_coo.schedule(updates=mock_coo.updates)


    def test_schedule_updates_too_short(self, mock_coo):
        """
        Test case: A tuple in updates has fewer than 3 elements. 
        (This relies on the ScheduleError being raised, which is implied 
        by the docstring, even if the specific validation logic isn't in the snippet.)
        """
        updates = [("2040-10-30 00:05", "template")] # Only 2 elements
        
        # We assume the full logic handles this validation and raises ScheduleError
        with pytest.raises(ScheduleError):
            mock_coo.schedule(updates=updates)
            
    def test_schedule_updates_too_long(self, mock_coo):
        """
        Test case: A tuple in updates has more than 3 elements.
        (Implied by the docstring.)
        """
        updates = [("2040-10-30 00:05", "template", "msg", "extra")] # 4 elements
        
        # We assume the full logic handles this validation and raises ScheduleError
        with pytest.raises(ScheduleError):
            mock_coo.schedule(updates=updates)
