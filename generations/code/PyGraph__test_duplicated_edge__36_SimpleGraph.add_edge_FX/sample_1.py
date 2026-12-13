import pytest
from py_graph_t.SimpleGraph import SimpleGraph
from py_graph_t.exceptions.SimpleGraphException import (
    EdgeDuplicatedException,
    LoopDetectedException,
    VertexNotExistsException
)

class TestSimpleGraphAddEdge:
    
    def setup_method(self):
        """Initializes a fresh graph and adds necessary vertices for testing."""
        self.graph = SimpleGraph()
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")

    # --- Success Cases ---

    def test_add_edge_success_no_name(self):
        """Tests successful addition of an edge without a specific name."""
        # A -> B
        result = self.graph.add_edge("A", "B")
        
        # Check return value (should be the representation of the edge)
        assert isinstance(result, str)
        assert f"A -> B" in result
        
        # Check internal state
        assert len(self.graph.edges) == 1
        edge = self.graph.edges[0]
        assert edge.vertex_a == self.graph.vertices["A"]
        assert edge.vertex_b == self.graph.vertices["B"]
        assert edge.name is None

    def test_add_edge_success_with_name(self):
        """Tests successful addition of an edge with a specific name."""
        # A -> C, named "AC_edge"
        result = self.graph.add_edge("A", "C", name="AC_edge")
        
        # Check return value
        assert isinstance(result, str)
        assert "A -> C" in result
        
        # Check internal state
        assert len(self.graph.edges) == 1
        edge = self.graph.edges[0]
        assert edge.name == "AC_edge"
        assert edge.vertex_a == self.graph.vertices["A"]
        assert edge.vertex_b == self.graph.vertices["C"]

    # --- Failure Cases ---

    def test_add_edge_raises_loop_detected_exception(self):
        """Tests that adding an edge from a vertex to itself raises LoopDetectedException."""
        with pytest.raises(LoopDetectedException):
            self.graph.add_edge("A", "A")

    def test_add_edge_raises_vertex_not_exists_source(self):
        """Tests that adding an edge with a nonexistent source vertex raises VertexNotExistsException."""
        with pytest.raises(VertexNotExistsException):
            self.graph.add_edge("Nonexistent", "B")

    def test_add_edge_raises_vertex_not_exists_target(self):
        """Tests that adding an edge with a nonexistent target vertex raises VertexNotExistsException."""
        with pytest.raises(VertexNotExistsException):
            self.graph.add_edge("A", "Nonexistent")
            
    def test_add_edge_raises_vertex_not_exists_both(self):
        """Tests that adding an edge where both vertices are nonexistent raises VertexNotExistsException."""
        with pytest.raises(VertexNotExistsException):
            self.graph.add_edge("Nonexistent1", "Nonexistent2")

    def test_add_edge_raises_edge_duplicated_exception(self):
        """Tests that adding an edge that already exists raises EdgeDuplicatedException."""
        # Add the edge successfully first
        self.graph.add_edge("A", "B")
        
        # Attempt to add the exact same edge again
        with pytest.raises(EdgeDuplicatedException):
            self.graph.add_edge("A", "B")
            
    def test_add_edge_duplicated_edge_with_different_name(self):
        """
        Tests that if the structure is duplicated (A->B), 
        even if the name is different, duplication is detected.
        """
        # Add the edge successfully first
        self.graph.add_edge("A", "B", name="First")
        
        # Attempt to add the exact same edge structure again, but with a new name
        with pytest.raises(EdgeDuplicatedException):
            self.graph.add_edge("A", "B", name="Second")
