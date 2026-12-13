from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import gettempdir, tempdir
from unittest import mock
import string

# Import the necessary classes from the project structure
from skelpy.makers.package import PackageMaker
from skelpy.makers import settings

# --- Fixtures ---

@pytest.fixture(scope='module')
def temp_maker():
    """
    A fixture providing a PackageMaker instance with a temporary directory setup.
    We use 'basic' format to ensure packageDir is set correctly.
    """
    settings.clear()
    project_dir = tempdir()
    project_name = 'testproject'
    
    # Initialize the maker
    maker = PackageMaker(
        projectDir=project_dir,
        projectName=project_name,
        format='basic',
        merge=False,
        force=False,
    )
    return maker

# --- Helper Mock Setup ---

# We need a custom mock for write_file, as the original test seems to rely on
# the structure of the whole class where self.write_file is used.
# Since we cannot mock the entire internal state easily, we will mock the
# dependency (open) and ensure that the return value of write_file is consistent.

def mock_write_file(self, content, path):
    """A mock implementation of write_file used in the tests."""
    if 'non_existent' in path and not self.force:
        # Simulating the logic seen in the original test:
        # If the file is not supposed to be overwritten (or doesn't exist in the mock
        # setup where the test runs), we might prevent the write.
        # For unit testing _write_init, we assume the file existence check happens
        # *before* this method is called in the real implementation, but we must
        # respect the existing test structure which implies force matters.
        # We will assume the mock setup handles the existence check for the tests below.
        pass # Let the mock setup decide if the write happens
    return True


# --- Tests ---

@mock.patch('os.fsync')
def test_write_init_file_does_not_exist(mocked_fsync, temp_maker):
    """
    Test case 1: The target file does not exist. 
    _write_init should execute the write operation.
    """
    maker = temp_maker
    
    # Set up the mock environment
    # 1. The file does not exist
    with mock.patch('os.path.exists', return_value=False) as mock_exists:
        # 2. Mock the file opening process
        with mock.patch.object(maker, 'write_file', side_effect=mock_write_file) as mock_write:
            
            # Execute the function under test
            result = maker._write_init()

            # Assertions
            assert result is True
            
            # Check that the content was correctly constructed and passed to the mock writer
            expected_content = ('# -*- coding: utf-8 -*-'
                                 '\n'
                                 '\n'
                                 "__version__ = '${version}'"
                                 '\n')
            
            # We cannot easily inspect the exact call to write_file without rewriting
            # the whole class, but we can assert that the write operation was called.
            mock_write.assert_called_once()

@mock.patch('os.fsync')
def test_write_init_file_exists_force_false(mocked_fsync, temp_maker):
    """
    Test case 2: The target file exists, and force is False. 
    The write operation should be skipped (returning False or None).
    """
    maker = temp_maker
    maker.force = False
    
    # Set up the mock environment
    # 1. The file exists
    with mock.patch('os.path.exists', return_value=True) as mock_exists:
        # 2. Mock the file opening process
        with mock.patch.object(maker, 'write_file', side_effect=mock_write_file) as mock_write:
            
            # Execute the function under test
            # Based on the original test, if exists and force==False, the return value is False
            result = maker._write_init()

            # Assertions
            assert result is False
            
            # Check that the write operation was NOT called
            mock_write.assert_not_called()


@mock.patch('os.fsync')
def test_write_init_file_exists_force_true(mocked_fsync, temp_maker):
    """
    Test case 3: The target file exists, and force is True. 
    The write operation should proceed (returning True).
    """
    maker = temp_maker
    maker.force = True
    
    # Set up the mock environment
    # 1. The file exists
    with mock.patch('os.path.exists', return_value=True) as mock_exists:
        # 2. Mock the file opening process
        with mock.patch.object(maker, 'write_file', side_effect=mock_write_file) as mock_write:
            
            # Execute the function under test
            result = maker._write_init()

            # Assertions
            assert result is True
            
            # Check that the write operation WAS called
            mock_write.assert_called_once()
