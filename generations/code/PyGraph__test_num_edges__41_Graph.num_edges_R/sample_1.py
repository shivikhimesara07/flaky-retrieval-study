import pytest
from py_graph_t.Graph import Graph

@pytest.fixture
def empty_graph():
    """Provides a graph with no vertices or edges."""
    g = Graph()
    return g

@pytest.fixture
def populated_graph():
    """Provides a graph with several edges."""
    g = Graph()
    # Assume these methods exist and work correctly for the test context
    g.add_vertex("a")
    g.add_vertex("b")
    g.add_vertex("c")
    g.add_edge("a", "b")
    g.add_edge("b", "c")
    g.add_edge("a", "c")
    return g

class TestGraphNumEdges:

    def test_empty_graph_has_zero_edges(self, empty_graph):
        """Test that a newly initialized graph has 0 edges."""
        assert empty_graph.num_edges() == 0

    def test_graph_with_some_edges_returns_correct_count(self, populated_graph):
        """Test that a graph with pre-existing edges returns the accurate count."""
        # Based on the setup (a->b, b->c, a->c), there should be 3 edges
        assert populated_graph.num_edges() == 3

    def test_incrementing_edges_updates_count(self):
        """Test that num_edges increases correctly after adding edges."""
        g = Graph()
        assert g.num_edges() == 0

        g.add_edge("v1", "v2")
        assert g.num_edges() == 1

        g.add_edge("v3", "v4")
        assert g.num_edges() == 2

        g.add_edge("v5", "v6")
        assert g.num_edges() == 3

    def test_decrementing_edges_updates_count(self):
        """Test that num_edges decreases correctly after deleting edges."""
        g = Graph()
        # Start with 3 edges
        g.add_edge("a", "b")
        g.add_edge("c", "d")
        g.add_edge("e", "f")
        assert g.num_edges() == 3

        # Delete one edge
        g.delete_edge("c", "d")
        assert g.num_edges() == 2

        # Delete another edge
        g.delete_edge("e", "f")
        assert g.num_edges() == 1

    def test_adding_and_deleting_edges_maintains_consistency(self):
        """Test a full cycle of adding and deleting to ensure state management is correct."""
        g = Graph()
        # 1. Add 2 edges
        g.add_edge("x", "y")
        g.add_edge("y", "z")
        assert g.num_edges() == 2

        # 2. Delete one
        g.delete_edge("x", "y")
        assert g.num_edges() == 1

        # 3. Add one more
        g.add_edge("z", "x")
        assert g.num_edges() == 2

        # 4. Delete all
        g.delete_edge("y", "z")
        g.delete_edge("z", "x")
        assert g.num_edges() == 0
