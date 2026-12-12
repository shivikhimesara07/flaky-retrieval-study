from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import gettempdir
from unittest import mock
from skelpy.makers.package import PackageMaker

@pytest.fixture(scope='function')
def package_maker():
    """Fixture for a PackageMaker instance."""
    # Use a temporary directory for project setup
    project_dir = gettempdir()
    project_name = 'test_package'
    
    # Create a mock instance of PackageMaker
    maker = PackageMaker(
        projectDir=project_dir,
        projectName=project_name,
        format='basic',
        merge=False,
        force=False,
    )
    return maker

def test_write_init_calls_write_file_with_correct_content(package_maker):
    """
    Tests that _write_init calls write_file with the correct template content 
    and file path, assuming write_file handles the actual saving logic.
    """
    # Mock the write_file method on the instance
    with mock.patch.object(package_maker, 'write_file', autospec=True) as mock_write_file:
        
        # Define the expected content template
        expected_content = ('# -*- coding: utf-8 -*-'
                             '\n'
                             '\n'
                             "__version__ = '${version}'"
                             '\n')
        
        # Define the expected file path
        expected_path = os.path.join(package_maker.packageDir, '__init__.py')
        
        # Call the method under test
        package_maker._write_init()
        
        # Assert that write_file was called exactly once
        mock_write_file.assert_called_once()
        
        # Assert that write_file was called with the correct arguments:
        # 1. The StringTemplate containing the content
        # 2. The target file path
        call_args = mock_write_file.call_args[0]
        
        written_template = call_args[0]
        file_path = call_args[1]
        
        assert isinstance(written_template, str)
        assert written_template == expected_content
        assert file_path == expected_path

def test_write_init_handles_non_basic_format(package_maker):
    """
    Tests that _write_init works correctly when the package format is not 'basic',
    ensuring self.packageDir is correctly set up.
    """
    # Reinitialize the maker with a different format to test the packageDir setup
    maker_src = PackageMaker(
        projectDir=gettempdir(),
        projectName='src_package',
        format='standard',
        merge=False,
        force=False,
    )
    
    # The packageDir should be projectDir/src/projectName for non-basic formats
    expected_path = os.path.join(gettempdir(), 'src', 'src_package', '__init__.py')

    with mock.patch.object(maker_src, 'write_file', autospec=True) as mock_write_file:
        maker_src._write_init()
        
        mock_write_file.assert_called_once()
        
        # Check the file path passed to write_file
        call_args = mock_write_file.call_args[0]
        file_path = call_args[1]
        
        assert file_path == expected_path
