import os
import pytest
from unittest.mock import MagicMock, patch
from skelpy.makers.package import PackageMaker

@pytest.fixture
def basic_maker():
    """Provides a PackageMaker initialized with 'basic' format."""
    # We need to create a mock instance where we can replace the create_dir method
    maker = PackageMaker(
        projectDir='/fake/project',
        projectName='my_project',
        format='basic',
        merge=False,
        force=False
    )
    return maker

@pytest.fixture
def src_maker():
    """Provides a PackageMaker initialized with 'src' format."""
    maker = PackageMaker(
        projectDir='/fake/project',
        projectName='my_project',
        format='src',
        merge=False,
        force=False
    )
    return maker

def test_create_package_dir_calls_create_dir_with_non_recursive_flag_for_basic_format(basic_maker):
    """
    Test that when format is 'basic', _create_package_dir sets recursive=False.
    """
    # Set up a mock for the dependent method: self.create_dir
    mock_create_dir = MagicMock(return_value=1)
    basic_maker.create_dir = mock_create_dir

    # Execute the function under test
    result = basic_maker._create_package_dir()

    # Assertions
    assert result == 1
    mock_create_dir.assert_called_once()
    
    # Check the arguments passed to create_dir
    call_args, call_kwargs = mock_create_dir.call_args
    assert call_kwargs['recursive'] is False
    assert call_kwargs['path'] == os.path.join('/fake/project', 'my_project')

def test_create_package_dir_calls_create_dir_with_recursive_flag_for_src_format(src_maker):
    """
    Test that when format is 'src', _create_package_dir sets recursive=True.
    """
    # Set up a mock for the dependent method: self.create_dir
    mock_create_dir = MagicMock(return_value=1)
    src_maker.create_dir = mock_create_dir

    # Execute the function under test
    result = src_maker._create_package_dir()

    # Assertions
    assert result == 1
    mock_create_dir.assert_called_once()

    # Check the arguments passed to create_dir
    call_args, call_kwargs = mock_create_dir.call_args
    assert call_kwargs['recursive'] is True
    assert call_kwargs['path'] == os.path.join('/fake/project', 'src', 'my_project')

def test_create_package_dir_handles_zero_return_from_create_dir(basic_maker):
    """
    Test that the return value is correctly passed through.
    """
    # Set up mock to return 0 (success/no change)
    mock_create_dir = MagicMock(return_value=0)
    basic_maker.create_dir = mock_create_dir

    # Execute
    result = basic_maker._create_package_dir()

    # Assert
    assert result == 0
