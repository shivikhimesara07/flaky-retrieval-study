import pytest
from ..py_graph_t.SimpleGraph import SimpleGraph
from ..py_graph_t.exceptions.SimpleGraphException import (
    EdgeDuplicatedException,
    LoopDetectedException,
    VertexNotExistsException
)

class TestSimpleGraphAddEdge:
    """
    Unit tests for SimpleGraph.add_edge method.
    """
    
    def setup_method(self):
        """Initialize a fresh graph and necessary vertices before each test."""
        self.graph = SimpleGraph()
        self.graph.add_vertex("a")
        self.graph.add_vertex("b")
        self.graph.add_vertex("c")

    # --- Success Cases ---

    def test_add_edge_success_basic(self):
        """Test successful addition of an edge without a name."""
        result = self.graph.add_edge("a", "b")
        
        # Check that the edge was added and the return value is correct (assuming show_edge returns something)
        # We primarily check that it didn't raise an exception.
        assert result is not None
        
        # Optional: Verify internal state (requires knowledge of SimpleGraph internals)
        # Since we don't have the full definition of SimpleEdge/Graph, we rely on the return value,
        # but we ensure the operation completes without error.

    def test_add_edge_success_with_name(self):
        """Test successful addition of an edge with a name."""
        result = self.graph.add_edge("a", "c", "ac_edge")
        
        assert result is not None
        
        # Verify the edge was added
        assert len(self.graph.edges) == 1

    # --- Failure Cases ---

    def test_add_edge_loop_detected(self):
        """Test that adding an edge from a vertex to itself raises LoopDetectedException."""
        with pytest.raises(LoopDetectedException) as excinfo:
            self.graph.add_edge("a", "a")
        
        assert "LoopDetectedException" in str(excinfo.value)

    def test_add_edge_vertex_a_not_exists(self):
        """Test that adding an edge where the source vertex does not exist raises VertexNotExistsException."""
        with pytest.raises(VertexNotExistsException) as excinfo:
            self.graph.add_edge("non_existent_a", "b")
            
        assert "VertexNotExistsException" in str(excinfo.value)

    def test_add_edge_vertex_b_not_exists(self):
        """Test that adding an edge where the target vertex does not exist raises VertexNotExistsException."""
        with pytest.raises(VertexNotExistsException) as excinfo:
            self.graph.add_edge("a", "non_existent_b")
            
        assert "VertexNotExistsException" in str(excinfo.value)

    def test_add_edge_duplicated(self):
        """Test that adding an identical edge twice raises EdgeDuplicatedException."""
        # Add the edge successfully the first time
        self.graph.add_edge("a", "b")
        
        # Try adding the same edge again
        with pytest.raises(EdgeDuplicatedException) as excinfo:
            self.graph.add_edge("a", "b")
            
        assert "EdgeDuplicatedException" in str(excinfo.value)
        
    def test_add_edge_with_name_duplicated(self):
        """Test that adding an edge with the same name twice raises EdgeDuplicatedException."""
        # Add the edge successfully the first time (with name)
        self.graph.add_edge("a", "b", "custom_name")
        
        # Try adding the same edge again (even if the name is the same)
        with pytest.raises(EdgeDuplicatedException):
            self.graph.add_edge("a", "b", "custom_name")
