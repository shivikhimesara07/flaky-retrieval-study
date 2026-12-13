import pytest
from ..py_graph_t.SimpleGraph import SimpleGraph
from ..py_graph_t.exceptions.SimpleGraphException import (
    EdgeDuplicatedException,
    LoopDetectedException,
    VertexNotExistsException
)

class TestSimpleGraphAddEdge:
    graph = SimpleGraph()

    def setup_method(self):
        self.graph = SimpleGraph()
        # Setup common vertices for successful testing
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")

    # --- Success Tests ---

    def test_add_edge_success_no_name(self):
        """Test adding a basic edge successfully."""
        result = self.graph.add_edge("A", "B")
        # Assuming show_edge returns a success indicator or the edge info
        assert result is not None
        # Verify the edge was actually added
        assert len(self.graph.edges) == 1

    def test_add_edge_success_with_name(self):
        """Test adding an edge successfully with a specific name."""
        result = self.graph.add_edge("A", "B", name="link_ab")
        assert result is not None
        # Verify the edge was added and the name is stored (assuming SimpleEdge stores the name)
        assert len(self.graph.edges) == 1
        # Note: We rely on SimpleEdge structure here; assuming the edge object contains the name.
        # If we could access the internal edge object:
        # assert self.graph.edges[0].name == "link_ab"

    # --- Failure Tests ---

    def test_add_edge_self_loop_detection(self):
        """Test that adding an edge from a vertex to itself raises LoopDetectedException."""
        with pytest.raises(LoopDetectedException):
            self.graph.add_edge("A", "A")

    def test_add_edge_vertex_a_not_exists(self):
        """Test that adding an edge where value_a is missing raises VertexNotExistsException."""
        with pytest.raises(VertexNotExistsException):
            self.graph.add_edge("MissingA", "B")

    def test_add_edge_vertex_b_not_exists(self):
        """Test that adding an edge where value_b is missing raises VertexNotExistsException."""
        with pytest.raises(VertexNotExistsException):
            self.graph.add_edge("A", "MissingB")

    def test_add_edge_both_vertices_not_exists(self):
        """Test that adding an edge where both vertices are missing raises VertexNotExistsException."""
        with pytest.raises(VertexNotExistsException):
            self.graph.add_edge("MissingA", "MissingB")

    def test_add_edge_duplicate_edge_detection(self):
        """Test that adding an identical edge twice raises EdgeDuplicatedException."""
        # 1. Add the edge successfully
        self.graph.add_edge("A", "B")

        # 2. Attempt to add the exact same edge again
        with pytest.raises(EdgeDuplicatedException):
            self.graph.add_edge("A", "B")

    def test_add_edge_duplicate_edge_with_name(self):
        """Test that adding an identical edge with a name raises EdgeDuplicatedException."""
        # 1. Add the edge successfully with a name
        self.graph.add_edge("A", "B", name="first")

        # 2. Attempt to add the exact same edge again
        with pytest.raises(EdgeDuplicatedException):
            self.graph.add_edge("A", "B", name="first")
