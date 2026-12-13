from __future__ import absolute_import, print_function
import os
import pytest
import string
from tempfile import gettempdir
from skelpy.makers import base, package, settings
from . import mock

# Fixture setup mimics the existing structure
@pytest.fixture(scope='module')
def maker1():
    settings.clear()
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project',
        'format': 'basic',
        'merge': False,
        'force': False,
    }
    # We use package.PackageMaker as specified in the prompt
    from skelpy.makers.package import PackageMaker
    return PackageMaker(**info)

@mock.patch('os.fsync')
def test_write_init_skelpy_package_maker(mocked_fsync, maker1):
    """
    Tests the logic of _write_init, covering existence and force flags.
    """
    
    # Content expected when writing
    content = ('# -*- coding: utf-8 -*-'
               '\n'
               '\n'
               "__version__ = '${version}'"
               '\n')
    
    # We need to mock base.open which is used by write_file
    with mock.patch.object(base, 'open', mock.mock_open(), create=True) as mocked_open:
        
        # --- Case 1: File exists and force == False (Should not write) ---
        with mock.patch('os.path.exists', return_value=True):
            # Setup: force=False, exists=True
            assert not maker1._write_init()
            # Assert: No write operation occurred
            mocked_open().write.assert_not_called()

        # --- Case 2: File exists and force == True (Should write) ---
        maker1.force = True
        with mock.patch('os.path.exists', return_value=True):
            # Setup: force=True, exists=True
            assert maker1._write_init()
            # Assert: Write operation occurred
            mocked_open().write.assert_called_once()
        
        # Reset force state
        maker1.force = False

        # --- Case 3: File does not exist (Should write) ---
        with mock.patch('os.path.exists', return_value=False):
            # Setup: force=False, exists=False
            assert maker1._write_init()
            # Assert: Write operation occurred with correct content
            mocked_open().write.assert_called_with(content)
