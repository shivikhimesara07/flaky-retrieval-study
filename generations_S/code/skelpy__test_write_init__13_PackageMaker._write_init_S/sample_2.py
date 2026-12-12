import os
import pytest
import string
from unittest.mock import Mock, call
from tempfile import TemporaryDirectory
from skelpy.makers.package import PackageMaker

# The function under test relies on self.write_file, which is part of BaseMaker.
# To test _write_init, we must mock write_file to observe what arguments are passed.

@pytest.fixture
def mock_maker_instance(tmp_path):
    """
    Fixture to create a PackageMaker instance, allowing us to patch its methods.
    We use a temporary directory for projectDir.
    """
    # We need a minimal setup for the constructor to run
    maker = PackageMaker(
        projectDir=str(tmp_path),
        projectName='test_pkg',
        format='basic',
        merge=False,
        force=False,
    )
    # Mock the dependency (write_file)
    maker.write_file = Mock()
    return maker

def test_write_init_calls_write_file_with_correct_path_and_template(mock_maker_instance):
    """
    Tests that _write_init correctly constructs the path and content 
    and passes them to write_file.
    """
    maker = mock_maker_instance
    
    # 1. Define expected components
    expected_content_template = (
        '# -*- coding: utf-8 -*-'
        '\n'
        '\n'
        "__version__ = '${version}'"
        '\n'
    )
    
    expected_init_file_path = os.path.join(maker.packageDir, '__init__.py')

    # 2. Execute the function under test
    maker._write_init()

    # 3. Assertions
    
    # Check if write_file was called exactly once
    mock_maker_instance.write_file.assert_called_once()
    
    # Check the arguments passed to write_file
    call_args, call_kwargs = mock_maker_instance.write_file.call_args
    
    # Check the file path argument
    assert call_args[1] == expected_init_file_path
    
    # Check the template argument
    # Note: The implementation uses string.Template(content), so we check the input to the constructor
    template_instance = call_args[0]
    assert isinstance(template_instance, string.Template)
    assert template_instance.data == expected_content_template


def test_write_init_handles_src_format_correctly(mock_maker_instance, tmp_path):
    """
    Ensures the package directory is correctly set up even if the format
    is 'src' (though _write_init doesn't rely on the structure, it relies 
    on the packageDir set by the constructor).
    """
    # Create a fresh maker instance explicitly using 'src' format
    maker = PackageMaker(
        projectDir=str(tmp_path),
        projectName='src_pkg',
        format='src',
        merge=False,
        force=False,
    )
    maker.write_file = Mock()
    
    # We verify the packageDir is set as expected by the constructor
    expected_pkg_dir = os.path.join(str(tmp_path), 'src', 'src_pkg')
    assert maker.packageDir == expected_pkg_dir

    # Execute the function under test
    maker._write_init()

    # Assert that the target path is derived from the correct packageDir
    expected_init_file_path = os.path.join(expected_pkg_dir, '__init__.py')
    
    mock_maker_instance.write_file.assert_called_once()
    call_args, _ = mock_maker_instance.write_file.call_args
    assert call_args[1] == expected_init_file_path


def test_write_init_handles_template_replacement_during_execution(mock_maker_instance):
    """
    Tests that the content template correctly uses the placeholder structure 
    which is later resolved by the caller of write_file.
    (This test confirms the string content definition is correct).
    """
    maker = mock_maker_instance
    
    # We simulate a scenario where the version has been set via settings
    maker.version = '2.5.0'
    
    # Execute the function under test
    maker._write_init()

    # The mock call to write_file receives a string.Template object.
    # We must check the template object's internal data attribute to verify the structure.
    call_args, _ = maker.write_file.call_args
    template_instance = call_args[0]
    
    # The content defined in the function is:
    # '# -*- coding: utf-8 -*-' + '\n' + '\n' + "__version__ = '${version}'" + '\n'
    # Since template objects store the raw data, we verify the structure.
    expected_template_data = (
        '# -*- coding: utf-8 -*-'
        '\n'
        '\n'
        "__version__ = '${version}'"
        '\n'
    )
    assert template_instance.data == expected_template_data
