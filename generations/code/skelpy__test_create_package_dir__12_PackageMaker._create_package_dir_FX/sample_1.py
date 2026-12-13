from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import gettempdir
from unittest import mock

# Assuming BaseMaker and PackageMaker are available in skelpy.makers
# For testing purposes, we need to define/mock the structure required by the tests.
# Since the prompt provides the class structure, we assume the necessary imports
# from skelpy.makers are correct.
from skelpy.makers.package import PackageMaker
from skelpy.makers import settings

# Fixture setup from the original tests
@pytest.fixture(scope='module')
def maker1():
    """Maker configured for 'basic' format."""
    settings.clear()
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project',
        'format': 'basic',
        'merge': False,
        'force': False,
    }
    return PackageMaker(**info)

@pytest.fixture(scope='module')
def maker2():
    """Maker configured for 'src' format."""
    settings.clear()
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project',
        'format': 'src',
        'merge': False,
        'force': False,
    }
    return PackageMaker(**info)


@mock.patch.object(PackageMaker, 'create_dir')
def test_create_package_dir_basic_format(mock_create_dir, maker1):
    """
    Tests that for 'basic' format, create_dir is called with recursive=False.
    """
    # The expected behavior for basic format is recursive=False
    mock_create_dir.return_value = 0
    
    # Execute the method under test
    result = maker1._create_package_dir()
    
    # Assert the return value
    assert result == 0
    
    # Assert that create_dir was called with the correct recursive flag (False)
    # The first argument is self.packageDir
    mock_create_dir.assert_called_once_with(maker1.packageDir, recursive=False)


@mock.patch.object(PackageMaker, 'create_dir')
def test_create_package_dir_src_format(mock_create_dir, maker2):
    """
    Tests that for 'src' format, create_dir is called with recursive=True.
    """
    # The expected behavior for src format is recursive=True
    mock_create_dir.return_value = 1
    
    # Execute the method under test
    result = maker2._create_package_dir()
    
    # Assert the return value
    assert result == 1
    
    # Assert that create_dir was called with the correct recursive flag (True)
    mock_create_dir.assert_called_once_with(maker2.packageDir, recursive=True)
