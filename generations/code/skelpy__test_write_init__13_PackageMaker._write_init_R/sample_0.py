from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import gettempdir
from skelpy.makers.package import PackageMaker
from skelpy.makers import settings
from . import mock
import string

# --- Fixtures ---

@pytest.fixture(scope='module')
def maker_basic():
    settings.clear()
    info = {
        'projectDir': gettempdir(),
        'projectName': 'basic_project',
        'format': 'basic',
        'merge': False,
        'force': False,
    }
    return PackageMaker(**info)

@pytest.fixture(scope='module')
def maker_src():
    settings.clear()
    info = {
        'projectDir': gettempdir(),
        'projectName': 'src_project',
        'format': 'src',
        'merge': False,
        'force': False,
    }
    return PackageMaker(**info)

# --- Tests ---

def test_write_init_basic_format(maker_basic):
    """
    Test _write_init when the package format is 'basic'.
    Checks content and file path correctness.
    """
    # We must mock write_file, as it's the method we are observing the interaction of.
    with mock.patch.object(maker_basic, 'write_file') as mocked_write:
        # Execute the method
        result = maker_basic._write_init()

        # 1. Check that write_file was called
        mocked_write.assert_called_once()

        # 2. Check the file path
        expected_path = os.path.join(maker_basic.packageDir, '__init__.py')
        
        # The call signature is write_file(content_template, file_path)
        # We check the second argument (the path)
        assert mocked_write.call_args[0][1] == expected_path

        # 3. Check the content template (the first argument)
        content_template = mocked_write.call_args[0][0]
        
        # The content is constructed as a template string:
        # '# -*- coding: utf-8 -*- \n \n __version__ = '${version}' \n'
        expected_content = ('# -*- coding: utf-8 -*-'
                            '\n'
                            '\n'
                            "__version__ = '${version}'"
                            '\n')
        
        # The content argument passed to write_file should be a string.Template object
        assert isinstance(content_template, string.Template)
        # We can't directly check the internal state of the template object, 
        # but we check if the template's pattern matches the expected content.
        # A robust check would involve checking the template's pattern attribute.
        assert str(content_template.pattern) == expected_content

        # 4. Check the return value
        assert result is mocked_write.return_value


def test_write_init_src_format(maker_src):
    """
    Test _write_init when the package format is 'src'.
    Ensures the functionality is identical regardless of package location.
    """
    # We must mock write_file, as it's the method we are observing the interaction of.
    with mock.patch.object(maker_src, 'write_file') as mocked_write:
        # Execute the method
        result = maker_src._write_init()

        # 1. Check that write_file was called
        mocked_write.assert_called_once()

        # 2. Check the file path
        expected_path = os.path.join(maker_src.packageDir, '__init__.py')
        assert mocked_write.call_args[0][1] == expected_path

        # 3. Check the content template (the first argument)
        content_template = mocked_write.call_args[0][0]
        
        expected_content = ('# -*- coding: utf-8 -*-'
                            '\n'
                            '\n'
                            "__version__ = '${version}'"
                            '\n')
        
        assert isinstance(content_template, string.Template)
        assert str(content_template.pattern) == expected_content

        # 4. Check the return value
        assert result is mocked_write.return_value
