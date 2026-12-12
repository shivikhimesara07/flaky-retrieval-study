from __future__ import absolute_import, print_function
import os
import pytest
import string
from tempfile import gettempdir
from skelpy.makers.package import PackageMaker # The function under test
from skelpy.makers import base, settings

# Helper fixture setup based on the project's existing patterns
@pytest.fixture(scope='module')
def maker1():
    # Setup standard defaults
    settings.clear()
    info = {
        'projectDir': gettempdir(),
        'projectName': 'project',
        'format': 'basic',
        'merge': False,
        'force': False,
    }
    return PackageMaker(**info)

# We must mock write_file because we are testing _write_init, 
# which relies on the functionality of write_file (which likely handles 
# existence checks and file IO).
@pytest.mark.parametrize("exists, force, expected_result", [
    # Case 1: File does not exist -> Should write and return True
    (False, False, True),
    # Case 2: File exists, force=False -> Should not write and return False
    (True, False, False),
    # Case 3: File exists, force=True -> Should write and return True
    (True, True, True),
])
def test_write_init_conditional_logic(maker1, exists, force, expected_result):
    # Setup the instance for the specific test case
    maker1.force = force
    
    # Mock the write_file method to simulate the underlying file operation logic
    # We use a side_effect to mimic the conditional behavior:
    # return False if exists and force is False, otherwise return True.
    def mock_write_file(content_template, path):
        if exists and not force:
            return False # Write is blocked
        return True # Write succeeds

    maker1.write_file = mock_write_file

    # Execute the method under test
    result = maker1._write_init()
    
    # Assert the result matches the expected outcome
    assert result == expected_result

def test_write_init_content_and_path(maker1):
    # Arrange: Force success to ensure the content generation is tested
    maker1.force = True
    def mock_write_file(content_template, path):
        # Verify the path structure
        assert path == os.path.join(maker1.packageDir, '__init__.py')
        # Verify the content template structure
        assert isinstance(content_template, string.Template)
        
        # Simulate successful write
        return True

    maker1.write_file = mock_write_file

    # Act
    result = maker1._write_init()

    # Assert
    assert result is True

def test_write_init_handles_different_package_format(maker1):
    # Arrange: Change the format to ensure packageDir is set correctly
    maker1.format = 'src_package'
    maker1.packageDir = None # Resetting to ensure constructor logic runs if setup was complex
    
    # Re-initialize the maker to correctly set packageDir
    info = {
        'projectDir': maker1.projectDir,
        'projectName': maker1.projectName,
        'format': 'src_package',
        'merge': False,
        'force': False,
    }
    maker1 = PackageMaker(**info)

    # Setup mock write_file
    def mock_write_file(content_template, path):
        # Verify the path structure for 'src_package' format
        expected_dir = os.path.join(maker1.projectDir, 'src', maker1.projectName)
        assert path == os.path.join(expected_dir, '__init__.py')
        return True

    maker1.write_file = mock_write_file
    
    # Act
    maker1._write_init()
