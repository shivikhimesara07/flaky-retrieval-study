import pytest
from py_graph_t.Graph import Graph
from py_graph_t.vertex.SimpleVertex import SimpleVertex
# We might need other elements if the graph creation logic relies on them,
# but for testing get_all_vertex, only Graph and SimpleVertex are strictly necessary
# for basic setup.

@pytest.fixture
def empty_graph():
    """Provides a Graph instance with no vertices or edges."""
    g = Graph()
    return g

@pytest.fixture
def populated_graph():
    """Provides a Graph instance with several vertices."""
    g = Graph()
    # Simulate adding vertices
    g.vertices = {}
    g.vertices["a"] = SimpleVertex("a")
    g.vertices["b"] = SimpleVertex("b")
    g.vertices["c"] = SimpleVertex("c")
    return g

class TestGraphGetAllVertex:
    
    def test_get_all_vertex_empty_graph(self, empty_graph):
        """
        Tests that an empty graph returns an empty dictionary.
        """
        result = empty_graph.get_all_vertex()
        assert result == {}
        assert isinstance(result, dict)

    def test_get_all_vertex_populated_graph(self, populated_graph):
        """
        Tests that a populated graph returns a dictionary containing all vertices.
        """
        expected_vertices = {
            "a": SimpleVertex("a"),
            "b": SimpleVertex("b"),
            "c": SimpleVertex("c")
        }
        
        result = populated_graph.get_all_vertex()
        
        # Check if the returned object is a dictionary
        assert isinstance(result, dict)
        
        # Check if the contents match the expected state
        assert result == expected_vertices

    def test_get_all_vertex_returns_internal_structure(self, populated_graph):
        """
        Ensures that the method correctly exposes the internal self.vertices structure.
        """
        result = populated_graph.get_all_vertex()
        
        # Verify that the keys are the vertex IDs
        expected_keys = {"a", "b", "c"}
        assert set(result.keys()) == expected_keys
        
        # Verify that the values are SimpleVertex objects
        assert all(isinstance(v, SimpleVertex) for v in result.values())
