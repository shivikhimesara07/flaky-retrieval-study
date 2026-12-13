from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import gettempdir, tempdir
import string
from unittest import mock

# Import the necessary components from the project structure
# We must rely on the structure shown in the existing test file
from skelpy.makers import base
from skelpy.makers.package import PackageMaker

# --- Fixtures and Setup ---

@pytest.fixture(scope='function')
def setup_maker():
    """Sets up a base PackageMaker instance for testing."""
    # We need a maker object, but we must ensure the state is clean
    # Since we are testing _write_init, we focus on controlling the dependencies
    
    project_dir = tempdir()
    project_name = 'test_project'
    
    # We need a base maker instance that handles the path construction
    # Since we are testing _write_init, we instantiate it directly
    maker = PackageMaker(
        projectDir=project_dir,
        projectName=project_name,
        format='basic',
        merge=False,
        force=False,
    )
    
    # Manually set the packageDir based on the 'basic' format logic for consistency
    maker.packageDir = os.path.join(project_dir, project_name)
    
    return maker

# --- Test Cases ---

@mock.patch('os.fsync')
def test_write_init_file_exists_and_not_forced(mocked_fsync, setup_maker):
    """
    Test case where the target file (__init__.py) already exists 
    and force=False. Writing should be blocked, and the return value should be False.
    """
    maker = setup_maker()
    maker.force = False
    
    # Mock the necessary dependencies to simulate existing file
    with mock.patch('os.path.exists', return_value=True):
        # We need to mock the underlying file operation (open) to check if it was called
        with mock.patch.object(base, 'open', mock.mock_open(), create=True) as mocked_open:
            
            # Run the function
            result = maker._write_init()
            
            # Assertions
            assert result is False
            # No file operations should have occurred if force is False
            mocked_open.assert_not_called()


@mock.patch('os.fsync')
def test_write_init_file_exists_and_forced(mocked_fsync, setup_maker):
    """
    Test case where the target file (__init__.py) already exists 
    and force=True. Writing should proceed, and the return value should be True.
    """
    maker = setup_maker()
    maker.force = True
    
    # Mock the necessary dependencies to simulate existing file
    with mock.patch('os.path.exists', return_value=True):
        # We need to mock the underlying file operation (open)
        with mock.patch.object(base, 'open', mock.mock_open(), create=True) as mocked_open:
            
            # Run the function
            result = maker._write_init()
            
            # Assertions
            assert result is True
            # File operations must have occurred
            mocked_open.assert_called()


@mock.patch('os.fsync')
def test_write_init_file_does_not_exist(mocked_fsync, setup_maker):
    """
    Test case where the target file does not exist. Writing should proceed, 
    and the return value should be True.
    """
    maker = setup_maker()
    # Ensure force is irrelevant, but we keep it False for this test
    maker.force = False 
    
    # Mock the necessary dependencies to simulate non-existent file
    with mock.patch('os.path.exists', return_value=False):
        # We need to mock the underlying file operation (open)
        with mock.patch.object(base, 'open', mock.mock_open(), create=True) as mocked_open:
            
            # Run the function
            result = maker._write_init()
            
            # Assertions
            assert result is True
            mocked_open.assert_called()

            # Verify the content written is correct
            expected_content = (
                '# -*- coding: utf-8 -*-'
                '\n'
                '\n'
                "__version__ = '${version}'\n"
            )
            
            # The mock_open object is the context manager handle
            # We check the arguments passed to the mocked open function
            mocked_open.assert_called_with(os.path.join(maker.packageDir, '__init__.py'), 'w')
            
            # We check the content written using the mock object's write method
            mocked_open().write.assert_called_with(expected_content)
