from __future__ import absolute_import, print_function
import os
import string
import pytest
from unittest.mock import MagicMock

# Assuming skelpy is accessible from the test environment
from skelpy.makers.package import PackageMaker
from skelpy.makers import base

@pytest.fixture
def setup_package_maker():
    """
    Fixture to create a PackageMaker instance, allowing easy mocking of
    the required methods (like write_file).
    """
    # We use a temporary directory to ensure paths are predictable but transient
    temp_dir = os.path.join(os.getcwd(), 'temp_test_project')
    
    # Initialize a basic maker (format='basic')
    maker = PackageMaker(
        projectDir=temp_dir,
        projectName='test_project',
        format='basic',
        merge=False,
        force=False
    )
    
    # Manually patch the write_file method before returning
    # We use a MagicMock to simulate the behavior of the real method
    maker.write_file = MagicMock(return_value=True)
    
    return maker

def test_write_init_success_basic_format(setup_package_maker):
    """
    Test that _write_init successfully creates the file and calls write_file
    with the correct content and path for the 'basic' format.
    """
    maker = setup_package_maker
    
    # 1. Execute the function under test
    result = maker._write_init()
    
    # 2. Assertions
    assert result is True
    
    # Check if write_file was called
    maker.write_file.assert_called_once()
    
    # Define the expected content string (before wrapping in Template)
    expected_content_string = ('# -*- coding: utf-8 -*-'
                                '\n'
                                '\n'
                                "__version__ = '${version}'"
                                '\n')
    
    # Define the expected file path
    expected_path = os.path.join(maker.packageDir, '__init__.py')
    
    # Check the arguments passed to write_file
    template_arg, path_arg = maker.write_file.call_args[0]
    
    # Check the path
    assert path_arg == expected_path
    
    # Check the content (it must be a string.Template object)
    assert isinstance(template_arg, string.Template)
    # Verify the template holds the correct base content
    assert template_arg.template == expected_content_string


def test_write_init_success_src_format(setup_package_maker):
    """
    Test that _write_init works correctly when the 'src' format is used,
    ensuring the package directory path is correctly calculated.
    """
    # Re-initialize the maker for 'src' format
    temp_dir = os.path.join(os.getcwd(), 'temp_src_project')
    maker = PackageMaker(
        projectDir=temp_dir,
        projectName='test_project',
        format='src', # Change format
        merge=False,
        force=False
    )
    maker.write_file = MagicMock(return_value=True)

    # 1. Execute the function under test
    result = maker._write_init()
    
    # 2. Assertions
    assert result is True
    
    # Check the expected file path for 'src' format
    expected_path = os.path.join(temp_dir, 'src', 'test_project', '__init__.py')
    
    # Check the arguments passed to write_file
    _, path_arg = maker.write_file.call_args[0]
    
    assert path_arg == expected_path


def test_write_init_handles_write_file_failure(setup_package_maker):
    """
    Test the return value when the underlying write_file method fails.
    """
    maker = setup_package_maker
    
    # Configure the mock to simulate failure (e.g., return False)
    maker.write_file.return_value = False
    
    # 1. Execute the function under test
    result = maker._write_init()
    
    # 2. Assertions
    assert result is False
    maker.write_file.assert_called_once()
