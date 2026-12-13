import pytest
from py_graph_t.SimpleGraph import SimpleGraph
from py_graph_t.edges.SimpleEdge import SimpleEdge
# Assuming these exceptions exist based on the function implementation
# Note: In a real project, we would ensure LoopDetectedException is available.
# For this exercise, we assume it is accessible alongside the others.
from py_graph_t.exceptions.SimpleGraphException import (
    VertexNotExistsException,
    EdgeDuplicatedException,
    LoopDetectedException
)

@pytest.fixture
def empty_graph():
    """Provides a fresh, empty SimpleGraph instance."""
    return SimpleGraph()

@pytest.fixture
def populated_graph(empty_graph):
    """Provides a SimpleGraph with at least one vertex and one edge."""
    g = empty_graph
    g.add_vertex("a")
    g.add_vertex("b")
    g.add_edge("a", "b", name="s_edge")
    return g

class TestSimpleGraphAddEdge:

    # --- Success Cases ---

    def test_add_edge_success_with_name(self, empty_graph):
        """Tests successful addition of an edge with a specific name."""
        result = empty_graph.add_edge("a", "b", name="new_edge")
        
        # Check if the edge exists in the internal structure
        assert len(empty_graph.edges) == 1
        
        # Check the return value (which is the result of show_edge)
        assert result is not None 
        
        # Verify the structure of the added edge
        added_edge = empty_graph.edges[0]
        assert added_edge.name == "new_edge"
        # We cannot assert vertex IDs directly without knowing the internal mapping, 
        # but we can check the general state.
        assert added_edge.vertex_a is not None
        assert added_edge.vertex_b is not None

    def test_add_edge_success_without_name(self, empty_graph):
        """Tests successful addition of an edge when no name is provided."""
        result = empty_graph.add_edge("a", "b")
        
        assert len(empty_graph.edges) == 1
        
        # Check the structure of the added edge
        added_edge = empty_graph.edges[0]
        assert added_edge.name is None
        assert added_edge.vertex_a is not None

    # --- Failure Cases (Preconditions) ---

    def test_add_edge_raises_loop_if_a_equals_b(self, empty_graph):
        """Tests that adding an edge from a vertex to itself raises LoopDetectedException."""
        empty_graph.add_vertex("a")
        
        with pytest.raises(LoopDetectedException):
            empty_graph.add_edge("a", "a")

    def test_add_edge_raises_vertex_not_exists_for_a(self, empty_graph):
        """Tests that adding an edge fails if the starting vertex (A) does not exist."""
        empty_graph.add_vertex("b") # Only 'b' exists
        
        with pytest.raises(VertexNotExistsException):
            empty_graph.add_edge("nonexistent_a", "b")

    def test_add_edge_raises_vertex_not_exists_for_b(self, empty_graph):
        """Tests that adding an edge fails if the ending vertex (B) does not exist."""
        empty_graph.add_vertex("a") # Only 'a' exists
        
        with pytest.raises(VertexNotExistsException):
            empty_graph.add_edge("a", "nonexistent_b")

    def test_add_edge_raises_edge_duplicated(self, populated_graph):
        """Tests that adding a duplicate edge raises EdgeDuplicatedException."""
        # Setup: populated_graph already has one edge ("a", "b")
        
        # Try to add the exact same edge again
        with pytest.raises(EdgeDuplicatedException):
            populated_graph.add_edge("a", "b", name="s_edge")
        
        # Ensure the state remains unchanged
        assert len(populated_graph.edges) == 1

    def test_add_edge_is_case_sensitive_for_vertices(self, empty_graph):
        """
        Tests that the graph treats different casing (e.g., 'a' vs 'A') 
        as distinct vertices, leading to VertexNotExistsException if only one exists.
        (Assuming the underlying implementation uses dictionary lookups which are case sensitive).
        """
        empty_graph.add_vertex("a")
        
        # 'A' does not exist
        with pytest.raises(VertexNotExistsException):
            empty_graph.add_edge("a", "A")
