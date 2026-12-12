from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import gettempdir
from unittest.mock import MagicMock, patch

# Assuming skelpy structure is available for imports
# We simulate the necessary imports based on the provided context
class BaseMaker:
    def create_dir(self, path, recursive=False):
        # Dummy implementation for context
        pass

# Import the target class structure
class PackageMaker(BaseMaker):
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
    
        # Simulate BaseMaker settings update
        self._update_settings = MagicMock()
        self._update_settings()

    def _create_package_dir(self):
        """create package directory structure"""
        recursive = True if self.format == 'src' else False
        return self.create_dir(self.packageDir, recursive=recursive)


@pytest.fixture
def setup_maker():
    """Provides a PackageMaker instance ready for testing."""
    project_dir = gettempdir()
    # Use 'basic' as default for setup, change format in tests
    maker = PackageMaker(
        projectDir=project_dir,
        projectName='test_pkg',
        format='basic',
        merge=False,
        force=False,
    )
    # Mock the create_dir method to isolate the logic of _create_package_dir
    maker.create_dir = MagicMock()
    return maker


def test_create_package_dir_basic_format(setup_maker):
    """
    Tests that _create_package_dir calls create_dir with recursive=False when format is 'basic'.
    """
    maker = setup_maker
    
    # Ensure format is 'basic' (default)
    maker.format = 'basic'
    
    # Execute the method
    maker._create_package_dir()
    
    # Assertions
    assert maker.create_dir.called
    # Verify the positional argument (packageDir) is correct
    expected_path = os.path.join(maker.projectDir, 'test_pkg')
    maker.create_dir.assert_called_with(expected_path, recursive=False)


def test_create_package_dir_src_format(setup_maker):
    """
    Tests that _create_package_dir calls create_dir with recursive=True when format is 'src'.
    """
    maker = setup_maker
    
    # Change format to 'src'
    maker.format = 'src'
    
    # Execute the method
    maker._create_package_dir()
    
    # Assertions
    assert maker.create_dir.called
    # Verify the positional argument (packageDir) is correct
    expected_path = os.path.join(maker.projectDir, 'src', 'test_pkg')
    maker.create_dir.assert_called_with(expected_path, recursive=True)


def test_create_package_dir_other_format(setup_maker):
    """
    Tests that _create_package_dir treats unknown formats as non-recursive (like 'basic').
    """
    maker = setup_maker
    
    # Use an unknown format
    maker.format = 'other_format'
    
    # Execute the method
    maker._create_package_dir()
    
    # Assertions
    assert maker.create_dir.called
    # The logic is: recursive = True if self.format == 'src' else False
    # Since 'other_format' != 'src', recursive must be False.
    maker.create_dir.assert_called_with(
        maker.packageDir, recursive=False
    )
