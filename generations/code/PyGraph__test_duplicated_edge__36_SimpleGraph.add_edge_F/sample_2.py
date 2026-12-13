import pytest
# Assuming the project structure allows these relative imports
from ..py_graph_t.SimpleGraph import SimpleGraph
from ..py_graph_t.exceptions.SimpleGraphException import (
    EdgeDuplicatedException,
    LoopDetectedException,
    VertexNotExistsException
)
# We assume SimpleEdge is needed for internal checks, but it's used by the SUT, 
# so we won't explicitly mock it unless necessary.

class TestSimpleGraphAddEdge:
    def setup_method(self):
        """Sets up a graph with known vertices for testing."""
        self.graph = SimpleGraph()
        # Manually setting vertices for predictable testing state
        self.graph.vertices = {
            "A": object(), 
            "B": object(), 
            "C": object()
        }
        # Note: In a real scenario, we would test the graph state after a 'add_vertex' call.
        # Since the SUT uses self.vertices.get(value), this setup is sufficient.

    def test_successful_edge_addition_unnamed(self):
        """Test adding a basic edge (A -> B) successfully."""
        result = self.graph.add_edge("A", "B")
        
        # Check if the operation succeeded and returned the expected output (from show_edge)
        assert result is not None
        # Check the internal state (this relies on knowledge of SimpleGraph implementation)
        assert len(self.graph.edges) == 1

    def test_successful_edge_addition_named(self):
        """Test adding a named edge (A -> B, name='custom_edge') successfully."""
        edge_name = "edge_AB"
        result = self.graph.add_edge("A", "B", name=edge_name)
        
        assert result is not None
        assert len(self.graph.edges) == 1
        
        # If we could inspect the edge object, we would check the name.
        # Since we rely on the public interface, checking the count is sufficient.

    # --- Edge Duplication Tests ---

    def test_duplicate_edge_raises_exception(self):
        """Test adding an edge that already exists raises EdgeDuplicatedException."""
        # 1. Add the edge once successfully
        self.graph.add_edge("A", "B")
        
        # 2. Attempt to add the exact same edge again
        with pytest.raises(EdgeDuplicatedException):
            self.graph.add_edge("A", "B")
        
        # Ensure the count did not change
        assert len(self.graph.edges) == 1

    # --- Vertex Existence Tests ---

    def test_missing_source_vertex_raises_exception(self):
        """Test adding an edge where the source vertex (A) does not exist."""
        with pytest.raises(VertexNotExistsException):
            self.graph.add_edge("Z", "B")

    def test_missing_target_vertex_raises_exception(self):
        """Test adding an edge where the target vertex (B) does not exist."""
        with pytest.raises(VertexNotExistsException):
            self.graph.add_edge("A", "Z")

    def test_both_missing_vertices_raises_exception(self):
        """Test adding an edge where neither vertex exists."""
        with pytest.raises(VertexNotExistsException):
            self.graph.add_edge("Z1", "Z2")

    # --- Loop Detection Tests ---

    def test_self_loop_raises_exception(self):
        """Test adding an edge from a vertex to itself raises LoopDetectedException."""
        with pytest.raises(LoopDetectedException):
            self.graph.add_edge("A", "A")

    def test_self_loop_with_name_raises_exception(self):
        """Test adding a named self-loop raises LoopDetectedException."""
        with pytest.raises(LoopDetectedException):
            self.graph.add_edge("B", "B", name="loop")

    # --- Edge Case: Disconnected Vertices (A -> C, where C is defined but A is not) ---
    # Note: This case is covered by test_missing_source_vertex_raises_exception, 
    # but it's good practice to ensure the error handling is robust.
    def test_one_vertex_exists_the_other_does_not(self):
        """
        Test case where A exists, but B does not. This relies on the 
        internal check `vertex_a is None or vertex_b is None`.
        """
        # A exists, B does not
        with pytest.raises(VertexNotExistsException):
            self.graph.add_edge("A", "Z")
