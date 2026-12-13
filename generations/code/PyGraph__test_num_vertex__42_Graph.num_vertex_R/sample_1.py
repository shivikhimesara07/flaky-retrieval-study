import pytest
from ..py_graph_t.Graph import Graph

@pytest.fixture
def empty_graph():
    """Fixture for a fresh, empty graph."""
    g = Graph()
    return g

@pytest.fixture
def populated_graph(empty_graph):
    """Fixture for a graph with multiple vertices."""
    g = empty_graph
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_vertex("C")
    return g

class TestGraphNumVertex:
    """Tests specifically focused on the graph's vertex counting mechanism."""

    def test_initial_state_is_zero(self, empty_graph: Graph):
        """
        Test that a newly instantiated graph has zero vertices.
        """
        assert empty_graph.num_vertex() == 0

    def test_num_vertices_after_adding_multiple(self, populated_graph: Graph):
        """
        Test that the count correctly reflects the number of vertices added.
        """
        # Populated_graph already has 3 vertices (A, B, C)
        assert populated_graph.num_vertex() == 3

    def test_num_vertices_after_adding_more(self, populated_graph: Graph):
        """
        Test that num_vertex increases correctly when new vertices are added.
        """
        # Initial state: 3 vertices
        assert populated_graph.num_vertex() == 3
        
        # Add two more vertices
        populated_graph.add_vertex("D")
        populated_graph.add_vertex("E")
        
        # Expected count: 3 + 2 = 5
        assert populated_graph.num_vertex() == 5

    def test_num_vertices_after_deleting_some(self, populated_graph: Graph):
        """
        Test that num_vertex decreases correctly when vertices are deleted.
        """
        # Initial state: 3 vertices
        assert populated_graph.num_vertex() == 3

        # Delete one vertex
        populated_graph.delete_vertex("A")
        assert populated_graph.num_vertex() == 2

        # Delete another
        populated_graph.delete_vertex("B")
        assert populated_graph.num_vertex() == 1
        
    def test_num_vertices_after_deleting_all(self, populated_graph: Graph):
        """
        Test that the count returns to zero after all vertices are deleted.
        """
        # Initial state: 3 vertices
        assert populated_graph.num_vertex() == 3

        # Delete all existing vertices
        populated_graph.delete_vertex("A")
        populated_graph.delete_vertex("B")
        populated_graph.delete_vertex("C")

        assert populated_graph.num_vertex() == 0
