from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import gettempdir
from skelpy.makers import base, package
from . import mock # Assuming mock is available in the test environment

# We need a mock base class to ensure PackageMaker can be instantiated
# without relying on the full complexity of BaseMaker if we only test the target method.
class MockBaseMaker(base.BaseMaker):
    pass

@pytest.fixture(scope='function')
def package_maker_src():
    """Setup for format='src' (recursive=True)"""
    # Create a custom maker to control the dependency (create_dir)
    class Maker(package.PackageMaker, MockBaseMaker):
        pass

    info = {
        'projectDir': gettempdir(),
        'projectName': 'src_project',
        'format': 'src',
        'merge': False,
        'force': False,
    }
    maker = Maker(**info)
    # Patch the dependency method *before* returning the instance
    maker.create_dir = mock.Mock()
    return maker

@pytest.fixture(scope='function')
def package_maker_basic():
    """Setup for format='basic' (recursive=False)"""
    # Create a custom maker to control the dependency (create_dir)
    class Maker(package.PackageMaker, MockBaseMaker):
        pass

    info = {
        'projectDir': gettempdir(),
        'projectName': 'basic_project',
        'format': 'basic',
        'merge': False,
        'force': False,
    }
    maker = Maker(**info)
    # Patch the dependency method *before* returning the instance
    maker.create_dir = mock.Mock()
    return maker


def test_create_package_dir_src_returns_value(package_maker_src):
    """
    Test that _create_package_dir correctly calls create_dir 
    with recursive=True and returns the result.
    """
    # Case 1: Success (return 1)
    package_maker_src.create_dir.return_value = 1
    result = package_maker_src._create_package_dir()
    
    # Assertions
    assert result == 1
    package_maker_src.create_dir.assert_called_with(
        package_maker_src.packageDir, recursive=True
    )
    
    # Case 2: Failure (return -1)
    package_maker_src.create_dir.return_value = -1
    result = package_maker_src._create_package_dir()
    assert result == -1
    package_maker_src.create_dir.assert_called_with(
        package_maker_src.packageDir, recursive=True
    )


def test_create_package_dir_basic_returns_value(package_maker_basic):
    """
    Test that _create_package_dir correctly calls create_dir 
    with recursive=False and returns the result.
    """
    # Case 1: Success (return 1)
    package_maker_basic.create_dir.return_value = 1
    result = package_maker_basic._create_package_dir()
    
    # Assertions
    assert result == 1
    package_maker_basic.create_dir.assert_called_with(
        package_maker_basic.packageDir, recursive=False
    )

    # Case 2: Failure (return -1)
    package_maker_basic.create_dir.return_value = -1
    result = package_maker_basic._create_package_dir()
    assert result == -1
    package_maker_basic.create_dir.assert_called_with(
        package_maker_basic.packageDir, recursive=False
    )
