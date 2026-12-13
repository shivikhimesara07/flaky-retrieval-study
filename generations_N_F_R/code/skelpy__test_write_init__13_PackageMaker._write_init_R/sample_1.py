from __future__ import absolute_import, print_function
import os
import string
import pytest
from tempfile import gettempdir
from skelpy.makers.package import PackageMaker

# --- Fixtures ---

@pytest.fixture(scope='module')
def maker_basic():
    """A PackageMaker instance using the 'basic' format."""
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project_basic',
        'format': 'basic',
        'merge': False,
        'force': False,
    }
    return PackageMaker(**info)

@pytest.fixture(scope='module')
def maker_src():
    """A PackageMaker instance using the 'src' format."""
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project_src',
        'format': 'src',
        'merge': False,
        'force': False,
    }
    return PackageMaker(**info)

# --- Test Cases ---

def get_expected_content():
    """Helper function to return the expected template string."""
    return ('# -*- coding: utf-8 -*-'
            '\n'
            '\n'
            "__version__ = '${version}'"
            '\n')


def test_write_init_basic_format(maker_basic):
    """Test that _write_init correctly generates and writes __init__.py for 'basic' format."""
    
    # We must mock the underlying mechanism (write_file) to test the calling behavior.
    with mock.patch.object(maker_basic, 'write_file', autospec=True) as mock_write:
        
        # 1. Execute the function
        result = maker_basic._write_init()
        
        # 2. Assertions
        assert result is not None
        assert mock_write.called
        
        # Expected path for 'basic' format
        expected_path = os.path.join(maker_basic.projectDir, maker_basic.projectName, '__init__.py')
        
        # Check that write_file was called with the correct arguments
        mock_write.assert_called_once()
        
        # Check the path argument
        args, _ = mock_write.call_args
        assert args[1] == expected_path
        
        # Check the content template argument
        template_input = args[0]
        
        # Since the content is created using string.Template, we check if the template input matches
        # the expected structure before rendering.
        expected_template = string.Template(get_expected_content())
        assert template_input is expected_template


def test_write_init_src_format(maker_src):
    """Test that _write_init correctly generates and writes __init__.py for 'src' format."""
    
    # We must mock the underlying mechanism (write_file) to test the calling behavior.
    with mock.patch.object(maker_src, 'write_file', autospec=True) as mock_write:
        
        # 1. Execute the function
        result = maker_src._write_init()
        
        # 2. Assertions
        assert result is not None
        assert mock_write.called
        
        # Expected path for 'src' format
        expected_path = os.path.join(maker_src.projectDir, 'src', maker_src.projectName, '__init__.py')
        
        # Check that write_file was called with the correct arguments
        mock_write.assert_called_once()
        
        # Check the path argument
        args, _ = mock_write.call_args
        assert args[1] == expected_path
        
        # Check the content template argument
        template_input = args[0]
        expected_template = string.Template(get_expected_content())
        assert template_input is expected_template
