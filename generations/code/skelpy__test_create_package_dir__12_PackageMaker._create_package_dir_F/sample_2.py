from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import gettempdir
from skelpy.makers import base, package, settings
from . import mock
from unittest.mock import patch

# --- Fixtures based on the provided example ---

@pytest.fixture(scope='module')
def maker1():
    """Maker initialized with format='basic'"""
    settings.clear()
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project_basic',
        'format': 'basic',
        'merge': False,
        'force': False,
    }
    # Note: We must ensure PackageMaker is imported from the correct location
    return package.PackageMaker(**info)

@pytest.fixture(scope='module')
def maker2():
    """Maker initialized with format='src'"""
    settings.clear()
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project_src',
        'format': 'src',
        'merge': False,
        'force': False,
    }
    return package.PackageMaker(**info)


@patch('skelpy.makers.package.PackageMaker.create_dir')
def test_create_package_dir_basic_format(mock_create_dir, maker1):
    """Test _create_package_dir when format is 'basic' (non-recursive)."""
    
    # Arrange
    # mock_create_dir is the dependency we are testing against
    expected_package_dir = os.path.join(maker1.projectDir, maker1.projectName)
    
    # Act
    result = maker1._create_package_dir()

    # Assert
    # 1. Check that create_dir was called with the correct directory
    mock_create_dir.assert_called_once_with(expected_package_dir, recursive=False)
    
    # 2. Check the return value (assuming the mock setup returns a fixed value for this test)
    # Since we are testing the *logic* of _create_package_dir, we rely on the return value
    # from the mocked create_dir, which we can control if necessary, but for now, just ensure it ran.
    assert result == mock_create_dir.return_value


@patch('skelpy.makers.package.PackageMaker.create_dir')
def test_create_package_dir_src_format(mock_create_dir, maker2):
    """Test _create_package_dir when format is 'src' (recursive)."""

    # Arrange
    expected_package_dir = os.path.join(maker2.projectDir, 'src', maker2.projectName)

    # Act
    result = maker2._create_package_dir()

    # Assert
    # 1. Check that create_dir was called with the correct directory
    mock_create_dir.assert_called_once_with(expected_package_dir, recursive=True)
    
    # 2. Check the return value
    assert result == mock_create_dir.return_value


# Since the original test demonstrated testing different return values (0, 1, -1)
# based on external state (like merge/existence), we duplicate the structure 
# to ensure the format dependency is correctly maintained across different states.

@patch('skelpy.makers.package.PackageMaker.create_dir')
def test_create_package_dir_multiple_states(mock_create_dir, maker1, maker2):
    """Test _create_package_dir logic across different formats and states."""
    
    # Setup mocks to return specific values to simulate different outcomes
    mock_create_dir.side_effect = [0, -1, 1]

    # --- Test 'basic' format (Non-recursive) ---
    
    # State 1: Basic, State 0 (e.g., existing/successful)
    maker1.merge = False
    result_basic_0 = maker1._create_package_dir()
    assert result_basic_0 == 0
    mock_create_dir.assert_called_with(os.path.join(maker1.projectDir, maker1.projectName), recursive=False)
    mock_create_dir.reset_mock()

    # State 2: Basic, State -1 (e.g., merge failure)
    maker1.merge = True
    result_basic_1 = maker1._create_package_dir()
    assert result_basic_1 == -1
    mock_create_dir.assert_called_with(os.path.join(maker1.projectDir, maker1.projectName), recursive=False)
    mock_create_dir.reset_mock()

    # --- Test 'src' format (Recursive) ---

    # State 3: Src, State 1 (e.g., successful creation)
    maker2.merge = False
    result_src_0 = maker2._create_package_dir()
    assert result_src_0 == 1
    mock_create_dir.assert_called_with(os.path.join(maker2.projectDir, 'src', maker2.projectName), recursive=True)
    mock_create_dir.reset_mock()
    
    # State 4: Src, State 1 (e.g., merge success)
    maker2.merge = True
    result_src_1 = maker2._create_package_dir()
    assert result_src_1 == 1
    mock_create_dir.assert_called_with(os.path.join(maker2.projectDir, 'src', maker2.projectName), recursive=True)
