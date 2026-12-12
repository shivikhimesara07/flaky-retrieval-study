from __future__ import absolute_import, print_function
import os
import pytest
from tempfile import mkdtemp
from skelpy.makers.package import PackageMaker
from unittest.mock import MagicMock, patch

@pytest.fixture
def setup_maker_basic():
    """Fixture for a PackageMaker initialized with 'basic' format."""
    temp_dir = mkdtemp()
    project_name = 'basic_project'
    maker = PackageMaker(
        projectDir=temp_dir,
        projectName=project_name,
        format='basic',
        merge=False,
        force=False,
    )
    return maker, temp_dir

@pytest.fixture
def setup_maker_src():
    """Fixture for a PackageMaker initialized with 'src' format."""
    temp_dir = mkdtemp()
    project_name = 'src_project'
    maker = PackageMaker(
        projectDir=temp_dir,
        projectName=project_name,
        format='src',
        merge=False,
        force=False,
    )
    return maker, temp_dir

def test_create_package_dir_basic_format(setup_maker_basic):
    """Test that 'basic' format uses non-recursive creation."""
    maker, _ = setup_maker_basic()
    
    # Mock the dependency: create_dir
    with patch.object(maker, 'create_dir') as mock_create_dir:
        
        # Execute the method under test
        result = maker._create_package_dir()

        # Assertions
        # 1. Check if create_dir was called
        mock_create_dir.assert_called_once()
        
        # 2. Check that 'recursive' argument was False
        call_args, call_kwargs = mock_create_dir.call_args
        assert call_kwargs['recursive'] is False
        
        # 3. Check the return value (assuming create_dir returns a standard status code)
        assert result == 1 # Assuming create_dir returns 1 on success
        
        # 4. Check the directory path used
        expected_path = os.path.join(maker.projectDir, maker.projectName)
        assert call_args[0] == expected_path

def test_create_package_dir_src_format(setup_maker_src):
    """Test that 'src' format uses recursive creation."""
    maker, _ = setup_maker_src()
    
    # Mock the dependency: create_dir
    with patch.object(maker, 'create_dir') as mock_create_dir:
        
        # Execute the method under test
        result = maker._create_package_dir()

        # Assertions
        # 1. Check if create_dir was called
        mock_create_dir.assert_called_once()
        
        # 2. Check that 'recursive' argument was True
        call_args, call_kwargs = mock_create_dir.call_args
        assert call_kwargs['recursive'] is True
        
        # 3. Check the return value
        assert result == 1 # Assuming create_dir returns 1 on success
        
        # 4. Check the directory path used
        expected_path = os.path.join(maker.projectDir, 'src', maker.projectName)
        assert call_args[0] == expected_path

def test_create_package_dir_other_format_is_basic(setup_maker_basic):
    """Test that unknown formats default to non-recursive behavior."""
    maker, _ = setup_maker_basic()
    
    # Temporarily set a non-'basic' and non-'src' format
    original_format = maker.format
    maker.format = 'some_other_format'
    
    # Mock the dependency: create_dir
    with patch.object(maker, 'create_dir') as mock_create_dir:
        
        # Execute the method under test
        maker._create_package_dir()

        # Assertions
        # The logic is: recursive = True if self.format == 'src' else False
        # Since 'some_other_format' != 'src', recursive must be False.
        call_args, call_kwargs = mock_create_dir.call_args
        assert call_kwargs['recursive'] is False
    
    # Restore state
    maker.format = original_format

def test_create_package_dir_calls_correct_path_for_basic(setup_maker_basic):
    """Ensure the correct packageDir is calculated and passed for 'basic' format."""
    maker, _ = setup_maker_basic()
    
    with patch.object(maker, 'create_dir') as mock_create_dir:
        maker._create_package_dir()
        
        # Check that the calculated path was used
        expected_path = os.path.join(maker.projectDir, maker.projectName)
        
        # Verify the first argument (the path)
        args, _ = mock_create_dir.call_args
        assert args[0] == expected_path

def test_create_package_dir_calls_correct_path_for_src(setup_maker_src):
    """Ensure the correct packageDir is calculated and passed for 'src' format."""
    maker, _ = setup_maker_src()
    
    with patch.object(maker, 'create_dir') as mock_create_dir:
        maker._create_package_dir()
        
        # Check that the calculated path was used
        expected_path = os.path.join(maker.projectDir, 'src', maker.projectName)
        
        # Verify the first argument (the path)
        args, _ = mock_create_dir.call_args
        assert args[0] == expected_path
