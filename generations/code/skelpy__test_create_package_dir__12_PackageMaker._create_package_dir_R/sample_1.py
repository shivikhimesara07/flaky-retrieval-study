from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import gettempdir
from skelpy.makers import package
from . import mock

# --- Fixtures setup (copied/adapted from existing project tests) ---

@pytest.fixture(scope='module')
def maker_basic():
    """Maker configured for 'basic' format (non-recursive directory creation)."""
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project',
        'format': 'basic',
        'merge': False,
        'force': False,
    }
    return package.PackageMaker(**info)

@pytest.fixture(scope='module')
def maker_src():
    """Maker configured for 'src' format (recursive directory creation)."""
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project',
        'format': 'src',
        'merge': False,
        'force': False,
    }
    return package.PackageMaker(**info)

# --- Tests ---

@mock.patch('skelpy.makers.package.PackageMaker.create_dir')
def test_create_package_dir_basic_format(mock_create_dir, maker_basic):
    """
    Tests that for 'basic' format, _create_package_dir calls create_dir with 
    recursive=False.
    """
    # Act
    maker_basic._create_package_dir()

    # Assert
    # Check the expected recursive state
    mock_create_dir.assert_called_once()
    
    # Check the arguments: the path must match the 'basic' logic
    expected_path = os.path.join(maker_basic.projectDir, maker_basic.projectName)
    
    # The signature is self.create_dir(self.packageDir, recursive=recursive)
    args, kwargs = mock_create_dir.call_args
    
    assert args[0] == expected_path
    assert kwargs.get('recursive') is False


@mock.patch('skelpy.makers.package.PackageMaker.create_dir')
def test_create_package_dir_src_format(mock_create_dir, maker_src):
    """
    Tests that for 'src' format, _create_package_dir calls create_dir with 
    recursive=True.
    """
    # Act
    maker_src._create_package_dir()

    # Assert
    mock_create_dir.assert_called_once()
    
    # Check the expected recursive state
    args, kwargs = mock_create_dir.call_args
    
    # Check the arguments: the path must match the 'src' logic
    expected_path = os.path.join(maker_src.projectDir, 'src', maker_src.projectName)
    
    assert args[0] == expected_path
    assert kwargs.get('recursive') is True


@mock.patch('skelpy.makers.package.PackageMaker.create_dir')
def test_create_package_dir_behavior_consistency(mock_create_dir, maker_basic):
    """
    Tests that _create_package_dir correctly returns the result of create_dir.
    """
    # Arrange
    # Set a specific return value for the mock
    mock_create_dir.return_value = 42

    # Act
    result = maker_basic._create_package_dir()

    # Assert
    assert result == 42
