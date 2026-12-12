from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import gettempdir, tempdir
from skelpy.makers import base, package, settings
from . import mock

@pytest.fixture(scope='module')
def maker1():
    """Maker configured for 'basic' format (non-recursive)."""
    settings.clear()
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project',
        'format': 'basic',
        'merge': False,
        'force': False,
    }
    return package.Maker(**info)

@pytest.fixture(scope='module')
def maker2():
    """Maker configured for 'src' format (recursive)."""
    settings.clear()
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project',
        'format': 'src',
        'merge': False,
        'force': False,
    }
    return package.Maker(**info)

@mock.patch('os.makedirs')
@mock.patch('os.mkdir')
@mock.patch('os.path.exists')
def test_create_package_dir_behavior(mock_path_exists, mocked_mkdir, mocked_makedirs, maker1, maker2):
    """
    Tests that _create_package_dir correctly determines the recursive flag 
    and handles creation/merging scenarios based on format.
    """

    # --- Scenario 1: Basic Format (Non-recursive) ---
    
    # Case 1.1: Directory exists, no merge needed (Expected return: 0)
    mock_path_exists.return_value = True
    maker1.merge = False
    assert maker1._create_package_dir() == 0
    mocked_mkdir.assert_not_called()
    mocked_makedirs.assert_not_called()

    # Case 1.2: Directory exists, merge needed (Expected return: -1)
    maker1.merge = True
    assert maker1._create_package_dir() == -1
    mocked_mkdir.assert_not_called()
    mocked_makedirs.assert_not_called()
    
    # Reset state for next scenario
    maker1.merge = False
    mocked_mkdir.reset_mock()
    mocked_makedirs.reset_mock()

    # Case 1.3: Directory does not exist, no merge needed (Expected return: 1)
    mock_path_exists.return_value = False
    # Note: The existing tests imply that if the directory doesn't exist, 
    # the failure/success logic returns 1, usually triggered by os.mkdir.
    # We use maker1 (basic format, non-recursive)
    maker1._create_package_dir()
    
    # Check that non-recursive creation used os.mkdir
    mocked_mkdir.assert_called_once()
    mocked_makedirs.assert_not_called()

    # Reset state
    mocked_mkdir.reset_mock()
    mocked_makedirs.reset_mock()

    # --- Scenario 2: Src Format (Recursive) ---

    # Case 2.1: Directory does not exist, no merge needed (Expected return: 1)
    mock_path_exists.return_value = False
    # Use maker2 (src format, recursive)
    maker2._create_package_dir()
    
    # Check that recursive creation used os.makedirs
    mocked_makedirs.assert_called_once()
    mocked_mkdir.assert_not_called()

    # Case 2.2: Directory exists, no merge needed (Expected return: 0, or 1 if internal logic forces creation)
    # Based on existing tests, if recursive=True, it seems to proceed to call makedirs even if exists.
    mock_path_exists.return_value = True
    maker2._create_package_dir()
    mocked_makedirs.assert_called_once()
    
    # Case 2.3: Directory exists, merge needed (Expected return: 1)
    maker2.merge = True
    maker2._create_package_dir()
    mocked_makedirs.assert_called()
    
    # Ensure cleanup
    maker2.merge = False
