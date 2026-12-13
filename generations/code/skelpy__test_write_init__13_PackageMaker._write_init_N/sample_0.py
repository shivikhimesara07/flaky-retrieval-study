import os
import string
import pytest
from unittest.mock import MagicMock, patch

# --- Mocking the necessary base classes for testing ---
# In a real project, these would be imported. Here we define them minimally
# to allow PackageMaker to function for the purpose of this unit test.

class BaseMaker:
    """Minimal base class needed for PackageMaker instantiation."""
    def __init__(self, projectDir, *args, **kwargs):
        pass

    def write_file(self, template, path):
        """Mock implementation of the file writing method."""
        # This mock method is what we will inspect in the tests.
        pass

class PackageMaker(BaseMaker):
    """
    The class under test, copied from the project structure.
    We rely on the mock/patch mechanism to ensure the instance used
    in the test has a mockable write_file method.
    """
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
        self._update_settings() # Mocked/irrelevant for this test

    def _update_settings(self):
        pass # Dummy method

    def _write_init(self):
        """create __init__.py in the package directory"""

        content = ('# -*- coding: utf-8 -*-'
                   '\n'
                   '\n'
                   "__version__ = '${version}'"
                   '\n')
        intFile = os.path.join(self.packageDir, '__init__.py')
        # Crucially, we call the method we are testing, relying on the mocked self.write_file
        return self.write_file(string.Template(content), intFile)


# --- Pytest Fixtures and Tests ---

@pytest.fixture
def mock_package_maker():
    """
    Fixture to create a PackageMaker instance where the write_file method
    is replaced by a MagicMock object for isolation.
    """
    # 1. Create a base instance
    pm = PackageMaker(
        projectDir="/mock/project",
        projectName="my_pkg",
        format="src",
        merge=False,
        force=False
    )

    # 2. Replace the actual write_file method with a mock
    pm.write_file = MagicMock()
    return pm

def test_write_init_calls_write_file_correctly(mock_package_maker):
    """
    Test that _write_init constructs the file path and calls write_file
    with the correct template and path.
    """
    pm = mock_package_maker
    
    # 1. Execute the method
    result = pm._write_init()

    # 2. Assertions
    
    # Check if write_file was called exactly once
    pm.write_file.assert_called_once()
    
    # Get the arguments passed to write_file
    args, _ = pm.write_file.call_args
    
    # Argument 1: The Template object (which wraps the content)
    template_arg = args[0]
    
    # The expected content string (including newlines)
    expected_content_str = (
        '# -*- coding: utf-8 -*-'
        '\n'
        '\n'
        "__version__ = '${version}'"
        '\n'
    )

    # Check if the content inside the template matches the expectation
    assert str(template_arg).strip() == expected_content_str.strip()

    # Argument 2: The absolute file path
    expected_file_path = os.path.join("/mock/project/src/my_pkg", "__init__.py")
    assert args[1] == expected_file_path
    
    # Check the return value (which is the result of the mocked write_file)
    assert result is None


def test_write_init_handles_basic_format_directory_structure(mock_package_maker):
    """
    Test that the internal package directory logic is correct, ensuring
    the target path is derived from the 'basic' format setup.
    """
    # Setup a specific instance for 'basic' format
    pm_basic = PackageMaker(
        projectDir="/mock/project",
        projectName="basic_pkg",
        format="basic", # This determines the packageDir
        merge=False,
        force=False
    )
    
    # Execute the method
    pm_basic._write_init()
    
    # Check the path passed to write_file
    args, _ = pm_basic.write_file.call_args
    
    expected_file_path = os.path.join("/mock/project/basic_pkg", "__init__.py")
    assert args[1] == expected_file_path


def test_write_init_handles_src_format_directory_structure(mock_package_maker):
    """
    Test that the internal package directory logic is correct, ensuring
    the target path is derived from the 'src' format setup.
    """
    # Setup a specific instance for 'src' format
    pm_src = PackageMaker(
        projectDir="/mock/project",
        projectName="src_pkg",
        format="src", # This determines the packageDir
        merge=False,
        force=False
    )
    
    # Execute the method
    pm_src._write_init()
    
    # Check the path passed to write_file
    args, _ = pm_src.write_file.call_args
    
    expected_file_path = os.path.join("/mock/project/src/src_pkg", "__init__.py")
    assert args[1] == expected_file_path
