from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import gettempdir
from skelpy.makers import package
from skelpy.makers import base
from . import mock # Assuming mock is available in the test environment

# --- Fixtures provided in the prompt ---

@pytest.fixture(scope='module')
def maker1():
    # Maker for 'basic' format
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project',
        'format': 'basic',
        'merge': False,
        'force': False,
    }
    return package.PackageMaker(**info)

@pytest.fixture(scope='module')
def maker2():
    # Maker for 'src' format
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project',
        'format': 'src',
        'merge': False,
        'force': False,
    }
    return package.PackageMaker(**info)

# --- Test Cases ---

@mock.patch('skelpy.makers.package.PackageMaker.create_dir')
def test_create_package_dir_basic_nonexistent(mock_create_dir, maker1):
    """
    Test basic format when directory does not exist (should not be recursive).
    """
    # Simulate create_dir returning 1 (creation successful)
    mock_create_dir.return_value = 1
    
    # Execute the function under test
    result = maker1._create_package_dir()
    
    assert result == 1
    # Check that create_dir was called with the correct arguments (non-recursive)
    mock_create_dir.assert_called_once_with(maker1.packageDir, recursive=False)

@mock.patch('skelpy.makers.package.PackageMaker.create_dir')
def test_create_package_dir_basic_existent(mock_create_dir, maker1):
    """
    Test basic format when directory already exists (should not be recursive).
    """
    # Simulate create_dir returning 0 (already exists)
    mock_create_dir.return_value = 0
    
    # Execute the function under test
    result = maker1._create_package_dir()
    
    assert result == 0
    # Check that create_dir was called with the correct arguments (non-recursive)
    mock_create_dir.assert_called_once_with(maker1.packageDir, recursive=False)


@mock.patch('skelpy.makers.package.PackageMaker.create_dir')
def test_create_package_dir_src_nonexistent(mock_create_dir, maker2):
    """
    Test 'src' format when directory does not exist (should be recursive).
    """
    # Simulate create_dir returning 1 (creation successful)
    mock_create_dir.return_value = 1

    # Execute the function under test
    result = maker2._create_package_dir()

    assert result == 1
    # Check that create_dir was called with the correct arguments (recursive)
    mock_create_dir.assert_called_once_with(maker2.packageDir, recursive=True)


@mock.patch('skelpy.makers.package.PackageMaker.create_dir')
def test_create_package_dir_src_existent(mock_create_dir, maker2):
    """
    Test 'src' format when directory already exists (should be recursive).
    """
    # Simulate create_dir returning 0 (already exists)
    mock_create_dir.return_value = 0

    # Execute the function under test
    result = maker2._create_package_dir()

    assert result == 0
    # Check that create_dir was called with the correct arguments (recursive)
    mock_create_dir.assert_called_once_with(maker2.packageDir, recursive=True)

def test_package_maker_format_affects_package_dir_generation():
    """
    Ensure that the packageDir is correctly set up during initialization based on format.
    (Helper test confirming the premise for the above tests)
    """
    project_dir = gettempdir()
    project_name = 'test_project'
    
    # Case 1: 'basic' format
    basic_maker = package.PackageMaker(project_dir, project_name, 'basic', False, False)
    assert basic_maker.packageDir == os.path.join(project_dir, project_name)

    # Case 2: 'src' format
    src_maker = package.PackageMaker(project_dir, project_name, 'src', False, False)
    assert src_maker.packageDir == os.path.join(project_dir, 'src', project_name)
