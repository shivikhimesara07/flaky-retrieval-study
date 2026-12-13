import pytest
from py_graph_t.Graph import Graph
from typing import Dict

@pytest.fixture
def empty_graph() -> Graph:
    """Fixture for a brand new, unpopulated Graph."""
    g = Graph()
    # Ensure self.vertices is initialized as an empty dict, not None
    g.vertices = {}
    return g

@pytest.fixture
def populated_graph() -> Graph:
    """Fixture for a Graph with vertices manually added."""
    g = Graph()
    g.vertices = {
        "A": object(),  # Use object() for generic vertex representation
        "B": object(),
        "C": object()
    }
    return g

class TestGraphGetAllVertex:
    
    def test_returns_empty_dict_when_no_vertices_exist(self, empty_graph: Graph):
        """
        Tests that get_all_vertex returns an empty dictionary if the graph 
        has not had any vertices added.
        """
        result = empty_graph.get_all_vertex()
        
        # Assert that the result is a dictionary
        assert isinstance(result, dict)
        # Assert that the dictionary is empty
        assert len(result) == 0
        assert result == {}

    def test_returns_correct_dict_when_vertices_are_populated(self, populated_graph: Graph):
        """
        Tests that get_all_vertex returns the complete dictionary of vertices 
        when vertices have been manually added.
        """
        expected_vertices: Dict = populated_graph.vertices
        
        result = populated_graph.get_all_vertex()
        
        # Assert that the returned object is the exact dictionary stored internally
        assert result == expected_vertices
        
        # Optional sanity check: check if the count is correct
        assert len(result) == 3

    def test_returns_the_internal_vertices_reference(self, populated_graph: Graph):
        """
        Tests that the method returns the direct reference to the internal 
        self.vertices dictionary, meaning modifications to the returned 
        object affect the graph state.
        """
        # Get the reference
        result = populated_graph.get_all_vertex()
        
        # Modify the returned object (e.g., add a new entry)
        result["D"] = object()
        
        # Check if the graph's internal state was modified
        assert len(populated_graph.get_all_vertex()) == 4
        assert "D" in populated_graph.vertices
