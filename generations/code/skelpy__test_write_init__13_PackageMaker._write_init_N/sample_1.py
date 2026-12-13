import pytest
import os
import string
from unittest.mock import MagicMock, patch
from skelpy.makers.package import PackageMaker
# We need a dummy BaseMaker for the constructor to work, although we will mock the methods
class BaseMaker:
    pass

# Fixture to set up a basic PackageMaker instance
@pytest.fixture
def package_maker():
    # Use temporary paths
    project_dir = "temp_project"
    project_name = "test_package"
    
    # Mock the necessary methods that PackageMaker relies on (like write_file)
    # We create a concrete class instance for testing
    maker = PackageMaker(project_dir, project_name, format='basic', merge=False, force=False)
    
    # Patch write_file *before* it is used in the test
    maker.write_file = MagicMock()
    return maker

def test_write_init_content_and_call(package_maker):
    """
    Tests that _write_init generates the correct content template
    and calls self.write_file with the correct path and template.
    """
    # 1. Execute the method
    result = package_maker._write_init()

    # 2. Assert the call to write_file
    # The expected file path
    expected_file_path = os.path.join(package_maker.packageDir, '__init__.py')
    
    # Check that write_file was called exactly once
    package_maker.write_file.assert_called_once()
    
    # Check the arguments passed to write_file
    template_arg, path_arg = package_maker.write_file.call_args[0]
    
    assert path_arg == expected_file_path
    
    # The template content check requires expanding the template manually
    expected_template_string = (
        '# -*- coding: utf-8 -*-'
        '\n'
        '\n'
        "__version__ = '${version}'"
        '\n'
    )
    
    # The template argument passed to write_file is a string.Template object.
    # We check if this object, when rendered, matches the expected content.
    assert template_arg.substitute(version='1.0.0') == expected_template_string

    # Check that the return value is the result of write_file
    assert result == package_maker.write_file.return_value

def test_write_init_format_specific_dir(package_maker):
    """
    Tests that the initialization process correctly uses the packageDir
    even if the format is not 'basic' (e.g., 'advanced').
    """
    # Setup a maker using a non-basic format
    project_dir = "temp_project"
    project_name = "test_package"
    
    # We must manually set the packageDir to what the constructor would create
    # For 'advanced' format, the constructor sets self.packageDir = os.path.join(projectDir, 'src', projectName)
    maker = PackageMaker(project_dir, project_name, format='advanced', merge=False, force=False)
    maker.write_file = MagicMock()

    # Execute
    maker._write_init()

    # Assert the correct directory was used in the file path
    expected_file_path = os.path.join(project_dir, 'src', project_name, '__init__.py')
    
    # Check the call arguments
    _, path_arg = maker.write_file.call_args[0]
    assert path_arg == expected_file_path

# Note: We do not need to test the content generation logic itself, 
# as that is handled by the template definition which is fixed in the source code, 
# but we ensure the resulting call uses the correct path structure.
