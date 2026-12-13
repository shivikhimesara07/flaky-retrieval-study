import os
import pytest
from unittest.mock import MagicMock, patch
from skelpy.makers.package import PackageMaker

# We need a base class for context, even if we mock the methods
class BaseMaker:
    def create_dir(self, path, recursive):
        """Mock implementation of the base class method."""
        pass

@pytest.fixture
def setup_maker():
    """Fixture to create a PackageMaker instance."""
    project_dir = "/tmp/project"
    project_name = "mypkg"
    # We pass the base class so the maker inherits the methods
    maker = PackageMaker(project_dir, project_name, format='basic', merge=False, force=False)
    return maker

@pytest.fixture
def setup_src_maker():
    """Fixture to create a PackageMaker instance using 'src' format."""
    project_dir = "/tmp/project"
    project_name = "mypkg"
    # Note: We must ensure PackageMaker inherits from BaseMaker for the methods to exist
    # Since the provided context is limited, we assume the actual class structure allows this.
    # For testing purposes, we use a dummy class structure that mimics the inheritance.
    class SrcPackageMaker(PackageMaker):
        pass
    return SrcPackageMaker(project_dir, project_name, format='src', merge=False, force=False)


@patch.object(PackageMaker, 'create_dir')
def test_create_package_dir_basic_sets_recursive_to_false(mock_create_dir, setup_maker):
    """
    Test that when format is 'basic', _create_package_dir calls create_dir with recursive=False.
    """
    # Arrange
    # The maker is already set up using 'basic' format
    maker = setup_maker
    
    # Act
    maker._create_package_dir()
    
    # Assert
    expected_path = os.path.join("/tmp/project", "mypkg")
    mock_create_dir.assert_called_once_with(expected_path, recursive=False)


@patch.object(PackageMaker, 'create_dir')
def test_create_package_dir_src_sets_recursive_to_true(mock_create_dir, setup_src_maker):
    """
    Test that when format is 'src', _create_package_dir calls create_dir with recursive=True.
    """
    # Arrange
    maker = setup_src_maker
    
    # Act
    maker._create_package_dir()
    
    # Assert
    expected_path = os.path.join("/tmp/project", "src", "mypkg")
    mock_create_dir.assert_called_once_with(expected_path, recursive=True)


def test_create_package_dir_returns_result_from_create_dir(setup_maker):
    """
    Test that _create_package_dir correctly returns the result of create_dir.
    (This tests the data flow integrity).
    """
    # Arrange
    maker = setup_maker
    expected_result = True
    
    # Mock the dependency (create_dir)
    with patch.object(maker, 'create_dir', return_value=expected_result) as mock_create_dir:
        # Act
        result = maker._create_package_dir()
        
        # Assert
        assert result == expected_result
        mock_create_dir.assert_called_once()
