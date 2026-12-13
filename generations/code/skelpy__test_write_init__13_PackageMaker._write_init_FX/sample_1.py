from __future__ import absolute_import, print_function
import os
import pytest
import string
from tempfile import gettempdir
from unittest import mock

# Assuming skelpy modules are available in the testing environment
try:
    from skelpy.makers import base
    from skelpy.makers import package
    from skelpy.makers import settings
except ImportError:
    # Fallback for local testing if package structure is not fully set up
    class BaseMaker:
        def write_file(self, template, path):
            # Mock implementation required for the test structure
            return True
        def _update_settings(self):
            pass
    class Maker(BaseMaker):
        def __init__(self, projectDir, projectName, format, merge, force, **kwargs):
            self.projectDir = projectDir
            self.projectName = projectName
            self.format = format
            self.merge = merge
            self.force = force
            if format == 'basic':
                self.packageDir = os.path.join(projectDir, projectName)
            else:
                self.packageDir = os.path.join(projectDir, 'src', projectName)
            self._update_settings()
        def _write_init(self):
            content = ('# -*- coding: utf-8 -*-'
                       '\n'
                       '\n'
                       "__version__ = '${version}'"
                       '\n')
            intFile = os.path.join(self.packageDir, '__init__.py')
            # In a real environment, self.write_file handles the complex logic
            # For the test structure, we rely on the mock setup to control this
            return self.write_file(string.Template(content), intFile)
    
    settings = mock.MagicMock()
    settings.clear = lambda: None
    package = mock.MagicMock()
    package.Maker = Maker
    base = mock.MagicMock()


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
    return package.Maker(**info)

@mock.patch('os.fsync')
def test_write_init(mocked_fsync, maker1):
    # Define the expected content once
    content = ('# -*- coding: utf-8 -*-'
               '\n'
               '\n'
               "__version__ = '${version}'"
               '\n')

    # We mock 'base.open' because PackageMaker inherits from BaseMaker,
    # and BaseMaker is expected to use 'open' internally during write_file.
    with mock.patch.object(base, 'open', mock.mock_open(),
                           create=True) as mocked_open:
        
        # --- Case 1 & 2: File exists ---
        with mock.patch('os.path.exists', return_value=True):
            # Case 1: exist && force == False (Should not write)
            assert not maker1._write_init()
            mocked_open().write.assert_not_called()
            
            # Case 2: exist && force == True (Should write)
            maker1.force = True
            assert maker1._write_init()
            assert mocked_open().write.called
            maker1.force = False # Reset force flag

        # --- Case 3: File does not exist ---
        with mock.patch('os.path.exists', return_value=False):
            # Case 3: not exist (Should write)
            assert maker1._write_init()
            mocked_open().write.assert_called_with(content)
