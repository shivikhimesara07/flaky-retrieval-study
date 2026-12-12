from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import gettempdir
from skelpy.makers import base, package, settings
from skelpy.makers.package import PackageMaker
from unittest import mock
import string

# Assuming 'mock' in the original test suite refers to a module containing mock helpers
# Since we are self-contained, we use standard unittest.mock

@pytest.fixture(scope='module')
def maker1():
    """Setup a PackageMaker instance for testing."""
    settings.clear()
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project',
        'format': 'basic',
        'merge': False,
        'force': False,
    }
    # We need to ensure that the base class methods used by PackageMaker 
    # (like write_file) are properly mocked or available.
    return PackageMaker(**info)

# We patch base.write_file because PackageMaker relies on it, 
# and we want to control its behavior (especially regarding existence and force).
@mock.patch('skelpy.makers.base.write_file')
@mock.patch('os.path.exists')
@mock.patch('os.fsync')
def test_write_init_no_write_when_exists_and_not_forced(mocked_fsync, mock_exists, mock_write_file, maker1):
    """Test that _write_init returns False when file exists and force is False."""
    
    # Setup: File exists, force is False
    mock_exists.return_value = True
    maker1.force = False
    
    # Ensure the mocked write_file returns False (as per the existing test pattern)
    mock_write_file.return_value = False

    # Execute
    assert not maker1._write_init()
    
    # Assert that write_file was never called
    mock_write_file.assert_not_called()


@mock.patch('skelpy.makers.base.write_file')
@mock.patch('os.path.exists')
@mock.patch('os.fsync')
def test_write_init_write_when_exists_and_forced(mocked_fsync, mock_exists, mock_write_file, maker1):
    """Test that _write_init returns True when file exists and force is True."""
    
    # Setup: File exists, force is True
    mock_exists.return_value = True
    maker1.force = True
    
    # Ensure the mocked write_file returns True
    mock_write_file.return_value = True

    # Execute
    assert maker1._write_init()
    
    # Assert that write_file was called
    mock_write_file.assert_called_once()


@mock.patch('skelpy.makers.base.write_file')
@mock.patch('os.path.exists')
@mock.patch('os.fsync')
def test_write_init_write_when_does_not_exist(mocked_fsync, mock_exists, mock_write_file, maker1):
    """Test that _write_init writes the file when it does not exist."""
    
    # Setup: File does not exist
    mock_exists.return_value = False
    
    # Ensure the mocked write_file returns True
    mock_write_file.return_value = True

    # Define the expected content structure
    expected_content = ('# -*- coding: utf-8 -*-'
                         '\n'
                         '\n'
                         "__version__ = '${version}'"
                         '\n')
    
    # Execute
    assert maker1._write_init()
    
    # Assert that write_file was called with the correct arguments
    mock_write_file.assert_called_once_with(
        string.Template(expected_content), 
        os.path.join(maker1.packageDir, '__init__.py')
    )
