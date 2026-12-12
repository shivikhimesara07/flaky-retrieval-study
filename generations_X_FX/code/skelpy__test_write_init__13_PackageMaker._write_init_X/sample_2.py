from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import gettempdir
from skelpy.makers.package import PackageMaker
from skelpy.makers import base # Needed for mocking BaseMaker methods
import mock # Assuming 'mock' is available or using unittest.mock

# Helper fixture setup copied from the example
@pytest.fixture(scope='module')
def maker1():
    # Note: We are assuming BaseMaker is structured such that setting attributes 
    # on the instance affects its behavior during _write_init.
    settings = mock.MagicMock() # Mocking settings if needed, but often not required for this function
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project',
        'format': 'basic',
        'merge': False,
        'force': False,
    }
    # Instantiate PackageMaker
    return PackageMaker(**info)


@mock.patch('os.fsync')
def test_write_init_file_exists_no_force(mocked_fsync, maker1):
    """Test that _write_init returns False when file exists and force is False."""
    # Mock the underlying file opening mechanism (BaseMaker relies on this)
    with mock.patch.object(base, 'open', mock.mock_open(), create=True) as mocked_open:
        # Mock os.path.exists to simulate the file being present
        with mock.patch('os.path.exists', return_value=True):
            # Force must be False for no write
            maker1.force = False
            
            # Act
            result = maker1._write_init()
            
            # Assert
            assert not result
            mocked_open().write.assert_not_called()

@mock.patch('os.fsync')
def test_write_init_file_exists_with_force(mocked_fsync, maker1):
    """Test that _write_init returns True and writes content when file exists and force is True."""
    content = ('# -*- coding: utf-8 -*-'
               '\n'
               '\n'
               "__version__ = '${version}'"
               '\n')

    with mock.patch.object(base, 'open', mock.mock_open(), create=True) as mocked_open:
        # Mock os.path.exists to simulate the file being present
        with mock.patch('os.path.exists', return_value=True):
            # Set force to True
            maker1.force = True
            
            # Act
            result = maker1._write_init()
            
            # Assert
            assert result
            # Check that the write method was called with the expected content
            mocked_open().write.assert_called_with(content)
            
            # Clean up state
            maker1.force = False

@mock.patch('os.fsync')
def test_write_init_file_does_not_exist(mocked_fsync, maker1):
    """Test that _write_init returns True and writes content when file does not exist."""
    content = ('# -*- coding: utf-8 -*-'
               '\n'
               '\n'
               "__version__ = '${version}'"
               '\n')

    with mock.patch.object(base, 'open', mock.mock_open(), create=True) as mocked_open:
        # Mock os.path.exists to simulate the file not being present
        with mock.patch('os.path.exists', return_value=False):
            # Force doesn't matter here, but we ensure it's False
            maker1.force = False
            
            # Act
            result = maker1._write_init()
            
            # Assert
            assert result
            # Check that the write method was called with the expected content
            mocked_open().write.assert_called_with(content)
