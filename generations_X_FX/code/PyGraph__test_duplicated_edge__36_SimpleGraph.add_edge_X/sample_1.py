import pytest
# Assuming SimpleGraph and its dependencies are accessible via the project structure
# We must import the exceptions used by the method
from py_graph_t.SimpleGraph import SimpleGraph
from py_graph_t.exceptions.SimpleGraphException import (
    EdgeDuplicatedException,
    LoopDetectedException,
    VertexNotExistsException
)

class TestSimpleGraphAddEdge:
    """Tests for SimpleGraph.add_edge"""

    def setup_method(self):
        """Setup a fresh graph instance before each test."""
        self.graph = SimpleGraph()
        # Add base vertices needed for most tests
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")

    # --- Happy Path Tests ---

    def test_add_edge_success(self):
        """Tests successful addition of an edge without a name."""
        result = self.graph.add_edge("A", "B")
        # Assuming show_edge returns some representation of the edge, 
        # we just check that it doesn't raise an exception and returns something.
        assert result is not None
        
        # Optional: Verify internal state (if available)
        # self.graph.edges should contain one edge
        assert len(self.graph.edges) == 1
        
    def test_add_edge_success_with_name(self):
        """Tests successful addition of an edge with a specific name."""
        name = "AB_link"
        result = self.graph.add_edge("A", "B", name=name)
        assert result is not None
        
        # Optional: Verify internal state (if available)
        # Check if the edge object has the correct name
        assert len(self.graph.edges) == 1
        # Note: Accessing SimpleEdge properties requires knowledge of the internal structure, 
        # but we confirm the successful execution.

    # --- Exception Handling Tests ---

    def test_add_edge_raises_loop_detected_exception(self):
        """Tests that adding an edge from a vertex to itself raises LoopDetectedException."""
        with pytest.raises(LoopDetectedException):
            self.graph.add_edge("A", "A")

    def test_add_edge_raises_vertex_not_exists_exception_source(self):
        """Tests that if the source vertex does not exist, VertexNotExistsException is raised."""
        with pytest.raises(VertexNotExistsException):
            self.graph.add_edge("NonExistent", "B")

    def test_add_edge_raises_vertex_not_exists_exception_target(self):
        """Tests that if the target vertex does not exist, VertexNotExistsException is raised."""
        with pytest.raises(VertexNotExistsException):
            self.graph.add_edge("A", "NonExistent")

    # --- Duplication Tests ---

    def test_add_edge_raises_edge_duplicated_exception(self):
        """Tests that attempting to add an existing edge raises EdgeDuplicatedException."""
        # Add the edge once successfully
        self.graph.add_edge("A", "B")
        
        # Attempt to add it again
        with pytest.raises(EdgeDuplicatedException):
            self.graph.add_edge("A", "B")
