from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import gettempdir
from skelpy.makers import package
# Assuming 'mock' is available from the original project structure
from . import mock 

@pytest.fixture(scope='module')
def maker_basic():
    settings.clear()
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project_basic',
        'format': 'basic',
        'merge': False,
        'force': False,
    }
    return package.PackageMaker(**info)

@pytest.fixture(scope='module')
def maker_src():
    settings.clear()
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project_src',
        'format': 'src',
        'merge': False,
        'force': False,
    }
    return package.PackageMaker(**info)


@mock.patch.object(package.PackageMaker, 'create_dir')
def test_create_package_dir_basic_format_non_recursive(mock_create_dir, maker_basic):
    """
    Tests that when format is 'basic', _create_package_dir calls create_dir 
    with recursive=False.
    """
    # Arrange
    expected_recursive = False
    
    # Act
    maker_basic._create_package_dir()

    # Assert
    mock_create_dir.assert_called_once_with(
        maker_basic.packageDir, 
        recursive=expected_recursive
    )

@mock.patch.object(package.PackageMaker, 'create_dir')
def test_create_package_dir_src_format_recursive(mock_create_dir, maker_src):
    """
    Tests that when format is 'src', _create_package_dir calls create_dir 
    with recursive=True.
    """
    # Arrange
    expected_recursive = True
    
    # Act
    maker_src._create_package_dir()

    # Assert
    mock_create_dir.assert_called_once_with(
        maker_src.packageDir, 
        recursive=expected_recursive
    )

@mock.patch.object(package.PackageMaker, 'create_dir')
def test_create_package_dir_basic_format_return_value(mock_create_dir, maker_basic):
    """
    Tests that _create_package_dir returns the result of create_dir 
    when format is 'basic'.
    """
    # Arrange
    mock_create_dir.return_value = 0 
    
    # Act
    result = maker_basic._create_package_dir()

    # Assert
    assert result == 0

@mock.patch.object(package.PackageMaker, 'create_dir')
def test_create_package_dir_src_format_return_value(mock_create_dir, maker_src):
    """
    Tests that _create_package_dir returns the result of create_dir 
    when format is 'src'.
    """
    # Arrange
    mock_create_dir.return_value = 1 
    
    # Act
    result = maker_src._create_package_dir()

    # Assert
    assert result == 1
