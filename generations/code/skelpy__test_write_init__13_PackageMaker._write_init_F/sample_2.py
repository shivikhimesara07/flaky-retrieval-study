from __future__ import absolute_import, print_function
import os
import pytest
import string
from tempfile import gettempdir
from unittest import mock
from skelpy.makers.package import PackageMaker

# We need a base class mock to satisfy the inheritance structure,
# as PackageMaker inherits from BaseMaker, and the existing test
# relies on mocking base methods.
class MockBaseMaker:
    def write_file(self, content, file_path):
        # Mock implementation: Assume write_file returns True unless explicitly
        # configured otherwise, simulating success.
        return True

@pytest.fixture(scope='function')
def package_maker():
    """Fixture providing a PackageMaker instance."""
    project_dir = gettempdir()
    project_name = 'test_project'
    
    # Use 'basic' format to test the default packageDir construction
    maker = PackageMaker(
        projectDir=project_dir,
        projectName=project_name,
        format='basic',
        merge=False,
        force=False,
    )
    return maker

@mock.patch('skelpy.makers.package.PackageMaker.write_file')
def test_write_init_calls_write_file_with_correct_content_and_path(mock_write_file, package_maker):
    """
    Tests that _write_init constructs the correct content and uses the correct package directory.
    """
    # 1. Check the expected path for 'basic' format
    expected_package_dir = os.path.join(gettempdir(), 'test_project')
    expected_init_path = os.path.join(expected_package_dir, '__init__.py')

    # 2. Execute the method
    package_maker._write_init()

    # 3. Verify the call to write_file
    mock_write_file.assert_called_once()

    # Get the arguments passed to write_file
    args, kwargs = mock_write_file.call_args
    
    # Check the file path
    actual_file_path = args[1]
    assert actual_file_path == expected_init_path
    
    # Check the content (which should be a string.Template object)
    actual_template = args[0]
    assert isinstance(actual_template, string.Template)
    
    # Check the template content
    expected_content_template = ('# -*- coding: utf-8 -*-'
                                 '\n'
                                 '\n'
                                 "__version__ = '${version}'"
                                 '\n')
    assert str(actual_template) == expected_content_template

@mock.patch('skelpy.makers.package.PackageMaker.write_file')
def test_write_init_uses_correct_path_for_src_format(mock_write_file, package_maker):
    """
    Tests that _write_init constructs the correct path when the format is not 'basic'.
    """
    # Setup a maker with 'src' format
    project_dir = gettempdir()
    project_name = 'src_project'
    maker = PackageMaker(
        projectDir=project_dir,
        projectName=project_name,
        format='src',
        merge=False,
        force=False,
    )

    # 1. Execute the method
    maker._write_init()
    
    # 2. Verify the call to write_file
    mock_write_file.assert_called_once()

    # Get the arguments passed to write_file
    args, _ = mock_write_file.call_args
    
    # Check the expected path structure: projectDir/src/projectName/__init__.py
    expected_init_path = os.path.join(project_dir, 'src', 'src_project', '__init__.py')
    actual_init_path = args[1]
    
    assert actual_init_path == expected_init_path
