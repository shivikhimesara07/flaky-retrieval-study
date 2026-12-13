from __future__ import absolute_import, print_function
import pytest
import os
from tempfile import gettempdir
from skelpy.makers.package import PackageMaker

# A dummy BaseMaker class structure is needed for type hinting/context, 
# although in the real project, this is inherited.
class BaseMaker:
    def create_dir(self, path, recursive=False):
        pass

# We use a fixture similar to the provided examples
@pytest.fixture(scope='function')
def basic_maker():
    info = {
        'projectDir': gettempdir(),
        'projectName': 'basic_project',
        'format': 'basic',
        'merge': False,
        'force': False,
    }
    # PackageMaker inherits BaseMaker functionality
    return PackageMaker(**info)

@pytest.fixture(scope='function')
def src_maker():
    info = {
        'projectDir': gettempdir(),
        'projectName': 'src_project',
        'format': 'src',
        'merge': False,
        'force': False,
    }
    return PackageMaker(**info)


# We mock the create_dir method, which is inherited from BaseMaker, 
# to observe what arguments _create_package_dir passes to it.
@pytest.mark.parametrize("maker_fixture, expected_recursive", [
    ('basic_maker', False),
    ('src_maker', True),
])
def test_create_package_dir_sets_recursive_flag(maker_fixture, expected_recursive, mocker):
    """
    Tests that _create_package_dir correctly determines the 'recursive' flag
    based on the maker's format.
    """
    maker = pytest.fixture_request.getfixturevalue(maker_fixture)
    
    # Mock the inherited create_dir method
    mock_create_dir = mocker.patch.object(maker, 'create_dir')
    
    # Execute the method under test
    maker._create_package_dir()
    
    # Assert that create_dir was called with the correct recursive flag
    mock_create_dir.assert_called_once()
    call_args = mock_create_dir.call_args[1]
    
    assert call_args['recursive'] == expected_recursive
    
    # Ensure the packageDir path is correct
    expected_path = (
        os.path.join(gettempdir(), 
                      'basic_project') if expected_recursive is False 
        else os.path.join(gettempdir(), 'src', 'src_project')
    )
    assert call_args[0] == expected_path
