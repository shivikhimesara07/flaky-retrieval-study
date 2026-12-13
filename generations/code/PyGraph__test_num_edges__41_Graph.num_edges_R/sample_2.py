import pytest
from py_graph_t.Graph import Graph
# Note: While the provided example fixtures use complex dependency imports (SimpleEdge, etc.),
# for testing num_edges, we only strictly need the Graph class itself.

@pytest.fixture
def empty_graph():
    """Provides a clean, empty Graph instance."""
    g = Graph()
    # Ensure internal state is reset if needed, although default __init__ is usually clean.
    g.vertices = {}
    g.edges = []
    return g

@pytest.fixture
def populated_graph():
    """Provides a Graph instance with a known number of edges (3, mimicking the existing fixture)."""
    g = Graph()
    g.vertices = {"a", "b", "c"}
    # Manually setting edges to simulate the setup used in the provided test examples
    g.edges = [
        ("a", "b", "s"),
        ("b", "c", "t"),
        ("a", "a", "d")
    ]
    return g

class TestGraphNumEdges:
    """Tests specifically targeting the num_edges method of the Graph class."""

    def test_initial_state_is_zero(self, empty_graph):
        """Test that a newly constructed graph has zero edges."""
        assert empty_graph.num_edges() == 0

    def test_fixed_number_of_edges(self, populated_graph):
        """Test that a graph with known edges reports the correct count."""
        # The fixture populated_graph has 3 edges
        assert populated_graph.num_edges() == 3

    def test_dynamic_edge_addition(self, empty_graph):
        """Test counting after adding edges dynamically."""
        # Assume graph methods exist to simulate adding edges
        # We use a helper method to simulate edge addition for this test
        
        # Test 1: 0 -> 1
        assert empty_graph.num_edges() == 0
        
        # Simulate adding one edge
        empty_graph.edges.append((1, 2, "e1"))
        assert empty_graph.num_edges() == 1
        
        # Test 2: 1 -> 2
        empty_graph.edges.append((2, 3, "e2"))
        assert empty_graph.num_edges() == 2

        # Test 3: 2 -> 3
        empty_graph.edges.append((3, 1, "e3"))
        assert empty_graph.num_edges() == 3

    def test_dynamic_edge_deletion(self, populated_graph):
        """Test counting after deleting edges dynamically."""
        
        # Start with 3 edges
        assert populated_graph.num_edges() == 3
        
        # Simulate deleting one edge (e.g., the last one)
        # We must ensure the list is not empty before popping
        if populated_graph.edges:
            populated_graph.edges.pop()
        
        # Test 1: 3 -> 2
        assert populated_graph.num_edges() == 2

        # Simulate deleting another edge
        if populated_graph.edges:
            populated_graph.edges.pop()
        
        # Test 2: 2 -> 1
        assert populated_graph.num_edges() == 1
        
        # Simulate deleting the last edge
        if populated_graph.edges:
            populated_graph.edges.pop()
        
        # Test 3: 1 -> 0
        assert populated_graph.num_edges() == 0
