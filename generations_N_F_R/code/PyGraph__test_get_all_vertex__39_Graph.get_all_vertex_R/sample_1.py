import pytest
from py_graph_t.Graph import Graph
from py_graph_t.vertex.SimpleVertex import SimpleVertex # Assuming this class exists based on other tests

# Helper class mimicry (if SimpleVertex is not available in the test environment)
class MockVertex:
    def __init__(self, name):
        self.name = name
    def __eq__(self, other):
        return isinstance(other, MockVertex) and self.name == other.name
    def __repr__(self):
        return f"MockVertex('{self.name}')"


@pytest.fixture
def empty_graph():
    """Fixture providing a completely empty Graph instance."""
    g = Graph()
    # Ensure vertices is explicitly empty, even if the constructor initializes it
    g.vertices = {}
    return g

@pytest.fixture
def populated_graph():
    """Fixture providing a Graph instance with some vertices."""
    g = Graph()
    # Manually populate the internal state to simulate successful additions
    g.vertices = {
        "a": SimpleVertex("a"),
        "b": SimpleVertex("b"),
        "c": SimpleVertex("c")
    }
    return g


class TestGraphGetAllVertex:
    """
    Test suite for the Graph.get_all_vertex method.
    """

    def test_empty_graph_returns_empty_dictionary(self, empty_graph: Graph):
        """
        Verify that get_all_vertex returns an empty dictionary when no vertices exist.
        """
        result = empty_graph.get_all_vertex()
        assert isinstance(result, dict)
        assert len(result) == 0
        assert result == {}

    def test_populated_graph_returns_all_vertices_correctly(self, populated_graph: Graph):
        """
        Verify that get_all_vertex returns the full dictionary mapping
        vertex IDs to vertex objects.
        """
        expected = {
            "a": SimpleVertex("a"),
            "b": SimpleVertex("b"),
            "c": SimpleVertex("c")
        }
        result = populated_graph.get_all_vertex()
        
        # Check for dictionary equality (which checks keys and values)
        assert result == expected
        
        # Ensure the returned items are actual vertex objects (if possible to check)
        for vertex_id, vertex_obj in result.items():
            assert hasattr(vertex_obj, 'name')

    def test_graph_with_single_vertex(self):
        """
        Test case for a graph containing exactly one vertex.
        """
        g = Graph()
        v1 = SimpleVertex("only")
        g.vertices = {"only": v1}

        expected = {"only": v1}
        result = g.get_all_vertex()

        assert result == expected
        assert len(result) == 1
