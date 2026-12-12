from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import TemporaryDirectory
from skelpy.makers import base
from skelpy.makers.package import PackageMaker
from unittest import mock

# Helper class to mock BaseMaker methods if needed, although we rely on
# the actual PackageMaker inheriting the methods.
# Since create_dir is defined in BaseMaker (and thus available to PackageMaker),
# we will mock it globally for the test run.


@pytest.fixture
def setup_maker(tmp_path):
    """Sets up a PackageMaker instance."""
    
    # We need a base object that has the necessary properties/methods.
    # Since PackageMaker inherits BaseMaker, we instantiate it normally.
    
    # We must mock the 'create_dir' method before returning the maker.
    # We use mock.patch on the class itself to ensure the mock is applied
    # to the instance methods.
    
    with mock.patch('skelpy.makers.package.PackageMaker.create_dir') as mock_create_dir:
        
        # Define a dummy BaseMaker if we needed to manually set it up,
        # but since we are calling the real PackageMaker, we just pass the mocks.
        
        # Create the maker instance
        maker = PackageMaker(
            projectDir=str(tmp_path),
            projectName='test_project',
            format='basic', # Default format
            merge=False,
            force=False,
        )
        
        # Attach the mock to the instance for later assertions
        maker.create_dir = mock_create_dir
        
        yield maker


def test_create_package_dir_basic_success(setup_maker):
    """
    Tests _create_package_dir when format is 'basic' (non-recursive).
    """
    # Arrange
    maker = setup_maker
    
    # Ensure the mock is reset before the test
    maker.create_dir.reset_mock()
    
    # Act
    result = maker._create_package_dir()
    
    # Assert
    # 1. Check the expected call to create_dir
    expected_dir = os.path.join(maker.projectDir, 'test_project')
    maker.create_dir.assert_called_once_with(expected_dir, recursive=False)
    
    # 2. Check the return value (assuming create_dir returns 1 on success,
    # based on existing test patterns, though the signature is not shown)
    # For robustness, we assume the mock returns a value, and we test that value.
    # If we assume the mock returns 1:
    maker.create_dir.return_value = 1
    result = maker._create_package_dir()
    assert result == 1


def test_create_package_dir_src_success(setup_maker):
    """
    Tests _create_package_dir when format is 'src' (recursive).
    """
    # Arrange
    maker = setup_maker
    maker.format = 'src'
    
    # Ensure the packageDir is updated correctly
    expected_dir = os.path.join(maker.projectDir, 'src', 'test_project')
    assert maker.packageDir == expected_dir
    
    maker.create_dir.reset_mock()
    
    # Act
    result = maker._create_package_dir()
    
    # Assert
    # 1. Check the expected call to create_dir
    maker.create_dir.assert_called_once_with(expected_dir, recursive=True)

    # 2. Check the return value (assuming the mock returns 1 on success)
    maker.create_dir.return_value = 1
    result = maker._create_package_dir()
    assert result == 1


def test_create_package_dir_handles_create_dir_failure(setup_maker):
    """
    Tests that _create_package_dir propagates errors/results from create_dir.
    """
    # Arrange
    maker = setup_maker
    maker.create_dir.return_value = 0 # Simulate failure/no change
    
    # Act
    result = maker._create_package_dir()
    
    # Assert
    assert result == 0


def test_create_package_dir_handles_create_dir_specific_failure(setup_maker):
    """
    Tests that _create_package_dir handles specific non-zero return codes 
    (e.g., if create_dir were to return -1 on critical failure).
    """
    # Arrange
    maker = setup_maker
    maker.create_dir.return_value = -1
    
    # Act
    result = maker._create_package_dir()
    
    # Assert
    assert result == -1


def test_create_package_dir_format_check_basic(setup_maker):
    """
    Verify that 'basic' format correctly sets recursive=False.
    """
    # Arrange
    maker = setup_maker
    maker.format = 'basic'
    
    # Act
    maker._create_package_dir()
    
    # Assert
    # Check the last argument passed to create_dir
    # (Note: This relies on the internal mock structure, but it's the most robust check available)
    args, kwargs = maker.create_dir.call_args
    assert kwargs['recursive'] is False


def test_create_package_dir_format_check_src(setup_maker):
    """
    Verify that 'src' format correctly sets recursive=True.
    """
    # Arrange
    maker = setup_maker
    maker.format = 'src'
    
    # Act
    maker._create_package_dir()
    
    # Assert
    # Check the last argument passed to create_dir
    args, kwargs = maker.create_dir.call_args
    assert kwargs['recursive'] is True
