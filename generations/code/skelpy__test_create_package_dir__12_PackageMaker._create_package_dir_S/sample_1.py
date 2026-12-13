from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import gettempdir
from skelpy.makers.package import PackageMaker
from unittest.mock import Mock

@pytest.fixture
def setup_maker(tmp_path_factory):
    """
    Creates a PackageMaker instance with necessary attributes.
    We need to mock the internal state to control 'format' and 'packageDir'.
    """
    temp_dir = tmp_path_factory.mktemp("project_root")
    
    # Initialize a basic maker
    maker = PackageMaker(
        projectDir=str(temp_dir), 
        projectName="test_proj", 
        format='basic', 
        merge=False, 
        force=False
    )
    
    # We need to ensure that the maker has a reference to self.create_dir
    # which it does because it inherits from BaseMaker (which we assume exists
    # and has the create_dir method). We will mock this method on the instance.
    
    # Patch the create_dir method on the instance
    maker.create_dir = Mock()
    
    return maker

def test_create_package_dir_basic_format(setup_maker):
    """
    Test behavior when format is 'basic'. Should be non-recursive (recursive=False).
    """
    maker = setup_maker
    maker.format = 'basic'
    
    # Pre-calculate the expected package directory
    expected_dir = os.path.join(maker.projectDir, maker.projectName)
    
    # Execute the method
    result = maker._create_package_dir()
    
    # Assertions
    maker.create_dir.assert_called_with(expected_dir, recursive=False)
    assert result == maker.create_dir.return_value


def test_create_package_dir_src_format(setup_maker):
    """
    Test behavior when format is 'src'. Should be recursive (recursive=True).
    """
    maker = setup_maker
    maker.format = 'src'
    
    # Pre-calculate the expected package directory
    expected_dir = os.path.join(maker.projectDir, 'src', maker.projectName)
    
    # Execute the method
    result = maker._create_package_dir()
    
    # Assertions
    maker.create_dir.assert_called_with(expected_dir, recursive=True)
    assert result == maker.create_dir.return_value


def test_create_package_dir_unknown_format_default_basic(setup_maker):
    """
    Test behavior when format is neither 'src' nor 'basic'. 
    It should default to non-recursive (recursive=False).
    """
    maker = setup_maker
    maker.format = 'unknown_format'
    
    # Pre-calculate the expected package directory (which is set in __init__
    # based on the 'else' branch logic, resulting in 'src' prefix)
    # Note: Although the format is 'unknown_format', the logic in __init__
    # dictates that packageDir = os.path.join(projectDir, 'src', projectName)
    expected_dir = os.path.join(maker.projectDir, 'src', maker.projectName)
    
    # Execute the method
    result = maker._create_package_dir()
    
    # Assertions
    # The current implementation of _create_package_dir checks only 'src'
    maker.create_dir.assert_called_with(expected_dir, recursive=False)
    assert result == maker.create_dir.return_value

def test_create_package_dir_handles_return_value(setup_maker):
    """
    Test that the return value of _create_package_dir is correctly passed 
    from the underlying create_dir method.
    """
    maker = setup_maker
    maker.format = 'basic'
    
    # Set a specific return value for the mocked dependency
    expected_return = 42
    maker.create_dir.return_value = expected_return
    
    # Execute the method
    result = maker._create_package_dir()
    
    # Assertions
    assert result == expected_return
