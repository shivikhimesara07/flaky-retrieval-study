import pytest
from py_graph_t.Graph import Graph

@pytest.fixture
def empty_graph():
    """Provides a clean, empty Graph instance."""
    g = Graph()
    return g

@pytest.fixture
def populated_graph(empty_graph):
    """Provides a Graph instance with several vertices."""
    g = empty_graph
    g.add_vertex("a")
    g.add_vertex("b")
    g.add_vertex("c")
    return g

class TestGraphNumVertex:
    """Tests for the Graph.num_vertex method."""

    def test_num_vertex_on_empty_graph(self, empty_graph):
        """Test that num_vertex returns 0 for a newly initialized graph."""
        assert empty_graph.num_vertex() == 0

    def test_num_vertex_after_adding_vertices(self, empty_graph):
        """Test the count increases correctly after adding vertices."""
        # Add 1 vertex
        empty_graph.add_vertex("a")
        assert empty_graph.num_vertex() == 1

        # Add 3 more vertices
        empty_graph.add_vertex("b")
        empty_graph.add_vertex("c")
        empty_graph.add_vertex("d")
        assert empty_graph.num_vertex() == 4

    def test_num_vertex_after_deleting_vertices(self, populated_graph):
        """Test the count decreases correctly after deleting vertices."""
        # Start with 3 vertices (a, b, c)
        assert populated_graph.num_vertex() == 3

        # Delete one vertex
        populated_graph.delete_vertex("a")
        assert populated_graph.num_vertex() == 2

        # Delete another vertex
        populated_graph.delete_vertex("c")
        assert populated_graph.num_vertex() == 1

    def test_num_vertex_full_cycle(self, empty_graph):
        """Test a full cycle of adding and deleting vertices."""
        # 1. Initial: 0
        assert empty_graph.num_vertex() == 0

        # 2. Add 3 vertices: 3
        empty_graph.add_vertex("v1")
        empty_graph.add_vertex("v2")
        empty_graph.add_vertex("v3")
        assert empty_graph.num_vertex() == 3

        # 3. Delete 1 vertex: 2
        empty_graph.delete_vertex("v1")
        assert empty_graph.num_vertex() == 2

        # 4. Add 1 vertex: 3
        empty_graph.add_vertex("v4")
        assert empty_graph.num_vertex() == 3

        # 5. Delete all remaining vertices: 0
        empty_graph.delete_vertex("v2")
        empty_graph.delete_vertex("v3")
        empty_graph.delete_vertex("v4")
        assert empty_graph.num_vertex() == 0
