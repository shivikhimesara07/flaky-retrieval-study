from __future__ import absolute_import, print_function
import os
import pytest
import string
from tempfile import TemporaryDirectory
from unittest.mock import Mock, MagicMock

# Mocking the necessary base classes and functions for testing isolation
# Since we cannot import the actual internal dependencies (like BaseMaker)
# we recreate the minimal required structure.
class MockBaseMaker:
    """A minimal mock of the base class to allow PackageMaker to function."""
    def write_file(self, content, path):
        # In a real test, this would handle the file writing.
        # Here, we just return a mock success indicator.
        return True

class PackageMaker(MockBaseMaker):
    def __init__(self, projectDir, projectName, format, merge, force, **kwargs):
        self.projectDir = projectDir
        self.projectName = projectName
        self.format = format
        self.merge = merge
        self.force = force
        if format == 'basic':
            self.packageDir = os.path.join(projectDir, projectName)
        else:
            self.packageDir = os.path.join(projectDir, 'src', projectName)
        # Mocked self._update_settings() is not needed for this test

    def _write_init(self):
        """create __init__.py in the package directory"""
        content = ('# -*- coding: utf-8 -*-'
                   '\n'
                   '\n'
                   "__version__ = '${version}'"
                   '\n')
        intFile = os.path.join(self.packageDir, '__init__.py')
        # Call the mock base method
        return self.write_file(string.Template(content), intFile)


@pytest.fixture
def temp_package_maker(tmp_path):
    """Fixture to create a PackageMaker instance pointing to a temporary directory."""
    temp_dir = tmp_path
    # Use 'basic' format for simplicity in path checking
    maker = PackageMaker(temp_dir, 'mypackage', 'basic', False, False)
    return maker


def test_write_init_successful_execution(temp_package_maker):
    """
    Tests that _write_init constructs the correct file path and calls write_file
    with the correct template content.
    """
    # 1. Setup: Replace the actual write_file method with a mock
    maker = temp_package_maker
    mock_write_file = MagicMock(return_value=True)
    maker.write_file = mock_write_file

    # 2. Execution
    result = maker._write_init()

    # 3. Assertions
    # A. Check the return value
    assert result is True

    # B. Check the call to write_file
    assert mock_write_file.call_count == 1

    # C. Check the arguments passed to write_file
    args, kwargs = mock_write_file.call_args
    
    # Check the file path
    expected_init_path = os.path.join(maker.packageDir, '__init__.py')
    assert args[1] == expected_init_path

    # Check the content template
    # The content structure is:
    # # -*- coding: utf-8 -*-
    # (newline)
    # (newline)
    # __version__ = '${version}'
    # (newline)
    
    expected_content_template = ('# -*- coding: utf-8 -*-'
                                  '\n'
                                  '\n'
                                  "__version__ = '${version}'"
                                  '\n')
    assert isinstance(args[0], string.Template)
    assert str(args[0]) == expected_content_template


def test_write_init_src_format_path(temp_package_maker):
    """
    Tests that _write_init correctly resolves the path when the format is 'src'.
    """
    maker = temp_package_maker
    
    # Manually set the format to 'src' to ensure the path is different
    maker.format = 'src'
    # Re-initialize to update self.packageDir
    maker.__init__(maker.projectDir, maker.projectName, 'src', False, False)
    
    # Mock write_file
    mock_write_file = MagicMock(return_value=True)
    maker.write_file = mock_write_file
    
    # Execution
    maker._write_init()
    
    # Assertion
    args, _ = mock_write_file.call_args
    
    # The packageDir for 'src' format is os.path.join(projectDir, 'src', projectName)
    expected_path = os.path.join(maker.projectDir, 'src', maker.projectName, '__init__.py')
    assert args[1] == expected_path


def test_write_init_handles_mock_write_file_failure(temp_package_maker):
    """
    Tests that _write_init returns the result of write_file, even if it fails (returns False).
    """
    maker = temp_package_maker
    
    # Setup the mock to return False
    mock_write_file = MagicMock(return_value=False)
    maker.write_file = mock_write_file
    
    # Execution
    result = maker._write_init()
    
    # Assertions
    assert result is False
    
    # Ensure the path was still calculated correctly
    args, _ = mock_write_file.call_args
    assert args[1].endswith('__init__.py')
