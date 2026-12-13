import pytest
from py_graph_t.Graph import Graph
from py_graph_t.util.ValueBinding import ValueBinding
from py_graph_t.edges.SimpleEdge import SimpleEdge
from py_graph_t.vertex.SimpleVertex import SimpleVertex
from py_graph_t.exceptions.SimpleGraphException import (
    VertexDuplicatedException,
    VertexNotExistsException,
    EdgeNotFoundException,
    EdgeNameExistsException
)

@pytest.fixture
def empty_graph():
    """Fixture for a completely empty graph."""
    g = Graph()
    # Ensure vertices and edges are clean
    g.vertices = dict()
    g.edges = []
    return g

@pytest.fixture
def graph_with_vertices(empty_graph):
    """Fixture for a graph containing multiple vertices."""
    g = empty_graph
    g.add_vertex("a")
    g.add_vertex("b")
    g.add_vertex("c")
    return g

@pytest.fixture
def graph_after_addition(graph_with_vertices):
    """Fixture for a graph after vertices have been added."""
    g = graph_with_vertices
    g.add_vertex("d")
    g.add_vertex("e")
    return g

@pytest.fixture
def graph_after_deletion(graph_with_vertices):
    """Fixture for a graph after vertices have been deleted."""
    g = graph_with_vertices
    g.delete_vertex("a")
    g.delete_vertex("c")
    return g

class TestGraphNumVertex:
    """Tests for the num_vertex method of the Graph class."""

    def test_num_vertex_on_empty_graph(self, empty_graph):
        """Test that num_vertex returns 0 for an empty graph."""
        assert empty_graph.num_vertex() == 0

    def test_num_vertex_standard_case(self, graph_with_vertices):
        """Test num_vertex with a standard number of vertices."""
        assert graph_with_vertices.num_vertex() == 3

    def test_num_vertex_after_adding_vertices(self, graph_with_vertices, graph_after_addition):
        """Test num_vertex after vertices have been added."""
        # Check the state after the fixture modification
        assert graph_after_addition.num_vertex() == 5

    def test_num_vertex_after_deleting_vertices(self, graph_with_vertices, graph_after_deletion):
        """Test num_vertex after vertices have been deleted."""
        # Initial count: 3 (a, b, c). After deletion: 1 (b remains).
        assert graph_after_deletion.num_vertex() == 1

    def test_num_vertex_independence_of_edges(self, graph_with_vertices):
        """
        Ensure num_vertex is independent of the number of edges.
        (This tests the implementation detail: num_vertex relies solely on self.vertices).
        """
        # Add many edges
        for i in range(10):
            graph_with_vertices.add_edge("a", "b", name=f"e{i}")
        
        # Check that the vertex count remains the same (3)
        assert graph_with_vertices.num_vertex() == 3
