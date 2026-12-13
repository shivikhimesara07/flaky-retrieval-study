from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import gettempdir
from unittest import mock

# Import the class under test
from skelpy.makers.package import PackageMaker

# Helper fixture to create a basic maker instance
@pytest.fixture
def basic_maker():
    # Note: We use a dummy projectDir/projectName as we are mocking create_dir
    info = {
        'projectDir': gettempdir(),
        'projectName': 'test_project',
        'format': 'basic',
        'merge': False,
        'force': False,
    }
    return PackageMaker(**info)

# Helper fixture to create a src maker instance
@pytest.fixture
def src_maker():
    info = {
        'projectDir': gettempdir(),
        'projectName': 'test_project',
        'format': 'src',
        'merge': False,
        'force': False,
    }
    return PackageMaker(**info)


@mock.patch('skelpy.makers.package.PackageMaker.create_dir')
def test_create_package_dir_basic_format(mock_create_dir, basic_maker):
    """
    Tests that for 'basic' format, create_dir is called with recursive=False.
    """
    # Arrange: mock_create_dir should return a success code (0)
    mock_create_dir.return_value = 0

    # Act
    result = basic_maker._create_package_dir()

    # Assert
    # 1. Check return value
    assert result == 0
    
    # 2. Check that create_dir was called correctly
    # self.packageDir for basic format is os.path.join(projectDir, projectName)
    expected_path = os.path.join(basic_maker.projectDir, basic_maker.projectName)
    mock_create_dir.assert_called_once_with(expected_path, recursive=False)


@mock.patch('skelpy.makers.package.PackageMaker.create_dir')
def test_create_package_dir_src_format(mock_create_dir, src_maker):
    """
    Tests that for 'src' format, create_dir is called with recursive=True.
    """
    # Arrange: mock_create_dir should return a success code (1)
    mock_create_dir.return_value = 1

    # Act
    result = src_maker._create_package_dir()

    # Assert
    # 1. Check return value
    assert result == 1

    # 2. Check that create_dir was called correctly
    # self.packageDir for src format is os.path.join(projectDir, 'src', projectName)
    expected_path = os.path.join(src_maker.projectDir, 'src', src_maker.projectName)
    mock_create_dir.assert_called_once_with(expected_path, recursive=True)

@mock.patch('skelpy.makers.package.PackageMaker.create_dir')
def test_create_package_dir_handles_failure(mock_create_dir, basic_maker):
    """
    Tests that failures reported by create_dir are correctly propagated.
    """
    # Arrange: mock_create_dir returns a failure code (-1)
    mock_create_dir.return_value = -1

    # Act
    result = basic_maker._create_package_dir()

    # Assert
    assert result == -1
    
    expected_path = os.path.join(basic_maker.projectDir, basic_maker.projectName)
    mock_create_dir.assert_called_once_with(expected_path, recursive=False)

@mock.patch('skelpy.makers.package.PackageMaker.create_dir')
def test_create_package_dir_handles_failure_src(mock_create_dir, src_maker):
    """
    Tests that failures reported by create_dir are correctly propagated for src format.
    """
    # Arrange: mock_create_dir returns a failure code (-1)
    mock_create_dir.return_value = -1

    # Act
    result = src_maker._create_package_dir()

    # Assert
    assert result == -1
    
    expected_path = os.path.join(src_maker.projectDir, 'src', src_maker.projectName)
    mock_create_dir.assert_called_once_with(expected_path, recursive=True)
