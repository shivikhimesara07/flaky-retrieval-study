from __future__ import absolute_import, print_function
import os
import pytest
import string
from tempfile import TemporaryDirectory
from skelpy.makers.package import PackageMaker

# Helper class setup needed because the provided code doesn't include BaseMaker
# We assume BaseMaker provides the structure that allows self.write_file to exist.
class MockBaseMaker:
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
        self.write_file = lambda template, path: None # Mock implementation
        self.projectDir = projectDir

# The original class definition is used for context, but we test the method directly.
# We need to patch dependencies within the test scope.

def test_write_init_success(tmp_path):
    """
    Tests that _write_init correctly constructs the content, path,
    and calls self.write_file with the expected arguments.
    """
    # 1. Setup a temporary environment
    project_dir = tmp_path
    project_name = "test_pkg"
    
    # 2. Initialize the maker (using a mock base to inject mockable write_file)
    maker = PackageMaker(
        projectDir=project_dir, 
        projectName=project_name, 
        format='basic', 
        merge=False, 
        force=False
    )

    # 3. Mock the write_file method to check its usage
    # We must patch the instance method, which requires accessing the internal structure
    # or ensuring the mock is set up correctly before the call.
    
    # Since we cannot easily mock instance methods from outside the class definition 
    # without complex patching, we will use a mock object and rely on monkeypatching 
    # the instance's write_file method.
    mock_write_file = pytest.approx(1) # A mock return value
    maker.write_file = mock_write_file
    
    # 4. Execute the function under test
    result = maker._write_init()

    # 5. Assertions
    
    # A. Check the return value
    assert result == mock_write_file

    # B. Check the expected file path
    expected_path = os.path.join(maker.packageDir, '__init__.py')
    
    # C. Check that write_file was called exactly once
    # Since we are testing the internal logic, we must check the arguments passed to the mock.
    # To do this robustly, we must modify the test structure to capture the arguments.
    
    # Re-running the test with a Spy/Mock that captures arguments:
    
    # Resetting the maker and using a controlled mock:
    maker_controlled = PackageMaker(
        projectDir=project_dir, 
        projectName=project_name, 
        format='basic', 
        merge=False, 
        force=False
    )
    
    captured_args = []
    def capturing_write_file(template, path):
        captured_args.append((template, path))
        return True

    maker_controlled.write_file = capturing_write_file
    maker_controlled._write_init()
    
    assert len(captured_args) == 1, "write_file was not called exactly once"
    
    # Check the path argument
    template, actual_path = captured_args[0]
    assert actual_path == expected_path, "The __init__.py path is incorrect"

    # Check the content template argument
    expected_content_template = (
        '# -*- coding: utf-8 -*-'
        '\n'
        '\n'
        "__version__ = '${version}'"
        '\n'
    )
    
    # We must ensure the passed template matches the required structure.
    # Since `string.Template(content)` is used, we check the string content itself.
    assert str(template) == expected_content_template, "The template content is incorrect"


def test_write_init_src_format(tmp_path):
    """
    Tests that _write_init works correctly when the package is in 'src' format.
    """
    project_dir = tmp_path
    project_name = "src_pkg"
    
    maker = PackageMaker(
        projectDir=project_dir, 
        projectName=project_name, 
        format='src', 
        merge=False, 
        force=False
    )

    # Setup a capturing mock
    captured_args = []
    def capturing_write_file(template, path):
        captured_args.append((template, path))
        return True
    
    maker.write_file = capturing_write_file
    maker._write_init()

    # Assertions
    assert len(captured_args) == 1, "write_file was not called exactly once"
    
    # Check the path argument
    expected_path = os.path.join(project_dir, 'src', project_name, '__init__.py')
    template, actual_path = captured_args[0]
    assert actual_path == expected_path, "The __init__.py path for src format is incorrect"
    
    # Check the content (same as basic format)
    expected_content_template = (
        '# -*- coding: utf-8 -*-'
        '\n'
        '\n'
        "__version__ = '${version}'"
        '\n'
    )
    assert str(template) == expected_content_template, "The template content is incorrect"


def test_write_init_template_execution(tmp_path):
    """
    Tests that the template is correctly constructed before execution (though execution 
    is handled by the caller of _write_init, we ensure the base string is right).
    """
    project_dir = tmp_path
    project_name = "template_test"
    
    maker = PackageMaker(
        projectDir=project_dir, 
        projectName=project_name, 
        format='basic', 
        merge=False, 
        force=False
    )

    # Setup a capturing mock
    captured_args = []
    def capturing_write_file(template, path):
        captured_args.append((template, path))
        return True
    
    maker.write_file = capturing_write_file
    maker._write_init()
    
    # Check the content template argument
    template, _ = captured_args[0]
    expected_content_template = (
        '# -*- coding: utf-8 -*-'
        '\n'
        '\n'
        "__version__ = '${version}'"
        '\n'
    )
    
    # Note: The actual implementation uses string.Template(content).
    # We are checking the raw content passed to the constructor.
    assert str(template) == expected_content_template, "The template content is incorrect."
