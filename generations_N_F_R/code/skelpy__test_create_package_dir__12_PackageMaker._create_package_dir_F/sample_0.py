from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import gettempdir
from unittest.mock import MagicMock

# Assuming the project structure allows direct import from the module root
# We need to import the class and its base dependency (which is likely defined in a separate file)
from skelpy.makers.package import PackageMaker
# We need BaseMaker to be available for the class structure, though we mock it away in the test.
# Since we are testing the derived class, we will patch the method on the instance.

@pytest.fixture(scope='function')
def basic_maker():
    """Fixture for PackageMaker initialized with 'basic' format."""
    # We need a mock base object if PackageMaker relies on it, but since we are testing
    # the method, we will mock the internal dependency (create_dir)
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project_basic',
        'format': 'basic',
        'merge': False,
        'force': False,
    }
    maker = PackageMaker(**info)
    # Ensure the method we are testing (create_dir) is mockable
    maker.create_dir = MagicMock()
    return maker

@pytest.fixture(scope='function')
def src_maker():
    """Fixture for PackageMaker initialized with 'src' format."""
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project_src',
        'format': 'src',
        'merge': False,
        'force': False,
    }
    maker = PackageMaker(**info)
    # Ensure the method we are testing (create_dir) is mockable
    maker.create_dir = MagicMock()
    return maker

def test_create_package_dir_basic_format(basic_maker):
    """
    Tests that for 'basic' format, _create_package_dir calls create_dir with recursive=False.
    """
    # Execute the method
    basic_maker._create_package_dir()

    # Assert that create_dir was called exactly once
    basic_maker.create_dir.assert_called_once()

    # Assert that the call arguments were correct:
    # 1. The packageDir (which is projectDir/projectName)
    expected_dir = os.path.join(basic_maker.projectDir, basic_maker.projectName)
    # 2. The recursive flag (False for basic format)
    basic_maker.create_dir.assert_called_with(expected_dir, recursive=False)

def test_create_package_dir_src_format(src_maker):
    """
    Tests that for 'src' format, _create_package_dir calls create_dir with recursive=True.
    """
    # Execute the method
    src_maker._create_package_dir()

    # Assert that create_dir was called exactly once
    src_maker.create_dir.assert_called_once()

    # Assert that the call arguments were correct:
    # 1. The packageDir (which is projectDir/src/projectName)
    expected_dir = os.path.join(src_maker.projectDir, 'src', src_maker.projectName)
    # 2. The recursive flag (True for src format)
    src_maker.create_dir.assert_called_with(expected_dir, recursive=True)

def test_create_package_dir_call_with_other_formats(basic_maker):
    """
    Tests behavior for formats that are not 'basic' or 'src' (should default to 'src' behavior 
    if the logic relies on a specific check, but here we test the current implementation's behavior).
    
    Since the implementation only checks `self.format == 'src'`, other formats will default
    to non-recursive behavior, matching the 'basic' path.
    """
    # Create a maker with an unusual format
    info = {
        'projectDir': gettempdir(),
        'projectName': 'odd_format',
        'format': 'unsupported_format',
        'merge': False,
        'force': False,
    }
    odd_maker = PackageMaker(**info)
    odd_maker.create_dir = MagicMock()

    # Execute the method
    odd_maker._create_package_dir()

    # Check the logic: recursive = True if self.format == 'src' else False
    # 'unsupported_format' != 'src', so recursive should be False.
    expected_dir = os.path.join(gettempdir(), 'odd_format')
    odd_maker.create_dir.assert_called_with(expected_dir, recursive=False)
