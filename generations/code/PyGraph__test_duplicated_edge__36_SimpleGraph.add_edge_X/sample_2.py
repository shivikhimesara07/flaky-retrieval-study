import pytest
from py_graph_t.SimpleGraph import SimpleGraph
from py_graph_t.exceptions.SimpleGraphException import (
    EdgeDuplicatedException,
    LoopDetectedException,
    VertexNotExistsException
)

class TestSimpleGraphAddEdge:
    """
    Tests for SimpleGraph.add_edge method.
    """
    
    def setup_method(self):
        # Initialize a fresh graph for each test
        self.graph = SimpleGraph()
        # Add necessary vertices for testing edge creation
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")

    def test_add_edge_success_no_name(self):
        """
        Tests successful addition of an edge without providing a name.
        """
        # Since we don't know the exact output of show_edge, we verify the addition happened
        result = self.graph.add_edge("A", "B")
        
        # Verify the edge is present
        assert self.graph.get_edge("A", "B") is not None
        
        # Verify the return value (assuming show_edge returns some truthy representation)
        assert result is not None

    def test_add_edge_success_with_name(self):
        """
        Tests successful addition of an edge providing a name.
        """
        edge_name = "A_to_B_link"
        result = self.graph.add_edge("A", "B", name=edge_name)

        # Verify the edge is present and has the correct name (if SimpleGraph allows inspection)
        assert self.graph.get_edge("A", "B").name == edge_name
        assert result is not None

    def test_add_edge_loop_detected(self):
        """
        Tests that adding an edge from a vertex to itself raises LoopDetectedException.
        """
        with pytest.raises(LoopDetectedException):
            self.graph.add_edge("A", "A")

    def test_add_edge_vertex_a_not_exists(self):
        """
        Tests that adding an edge when the source vertex does not exist raises VertexNotExistsException.
        """
        with pytest.raises(VertexNotExistsException):
            self.graph.add_edge("D", "A")

    def test_add_edge_vertex_b_not_exists(self):
        """
        Tests that adding an edge when the target vertex does not exist raises VertexNotExistsException.
        """
        with pytest.raises(VertexNotExistsException):
            self.graph.add_edge("A", "Z")

    def test_add_edge_duplicate_edge(self):
        """
        Tests that adding an edge that already exists raises EdgeDuplicatedException.
        """
        # Add the edge first
        self.graph.add_edge("A", "B")

        # Attempt to add the same edge again
        with pytest.raises(EdgeDuplicatedException):
            self.graph.add_edge("A", "B")
            
    def test_add_edge_idempotency_check(self):
        """
        Ensures that adding a non-existent edge does not raise an exception if the vertices exist.
        (Sanity check for successful operation)
        """
        # This should pass if vertices A and B exist
        try:
            result = self.graph.add_edge("A", "C")
            assert result is not None
        except Exception as e:
            pytest.fail(f"Adding a new edge unexpectedly failed: {e}")
