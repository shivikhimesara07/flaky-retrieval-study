import pytest
from ..py_graph_t.SimpleGraph import SimpleGraph
from ..py_graph_t.exceptions.SimpleGraphException import (
    EdgeDuplicatedException,
    LoopDetectedException,
    VertexNotExistsException
)
# Assuming SimpleEdge is needed for internal checks, though not strictly required for the test logic
# if we only test the public interface, but it's good practice to import all dependencies.
# We rely on the internal structure of SimpleGraph to handle edge objects.


class TestSimpleGraphAddEdge:
    """
    Tests for the SimpleGraph.add_edge method.
    """

    def setup_method(self):
        # Initialize a fresh graph for every test
        self.graph = SimpleGraph()
        # Pre-add vertices necessary for most tests
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")

    # --- Success Scenarios ---

    def test_add_edge_success_basic(self):
        """Tests successful addition of a standard edge."""
        # Since we don't have the implementation of show_edge, we assert the call executes cleanly.
        result = self.graph.add_edge("A", "B")
        # We assume show_edge returns something truthy if successful
        assert result is not None
        # Check internal state: the edge should exist
        assert len(self.graph.edges) == 1

    def test_add_edge_success_with_name(self):
        """Tests successful addition of an edge when a name is provided."""
        result = self.graph.add_edge("A", "C", name="AC_edge")
        assert result is not None
        # Check internal state
        assert len(self.graph.edges) == 1
        # Optionally, check the name property of the added edge (requires accessing internal structure)
        added_edge = self.graph.edges[0]
        # Assuming SimpleEdge exposes a name attribute
        # Note: This check is dependent on the structure of SimpleEdge
        assert added_edge.name == "AC_edge"

    # --- Failure Scenarios: Loop Detection ---

    def test_add_edge_loop_detected(self):
        """Tests raising LoopDetectedException when source and target are the same."""
        with pytest.raises(LoopDetectedException):
            self.graph.add_edge("A", "A")

    # --- Failure Scenarios: Vertex Existence ---

    def test_add_edge_vertex_a_not_exists(self):
        """Tests raising VertexNotExistsException when the starting vertex does not exist."""
        # "Z" is not in the pre-added vertices ("A", "B", "C")
        with pytest.raises(VertexNotExistsException):
            self.graph.add_edge("Z", "B")

    def test_add_edge_vertex_b_not_exists(self):
        """Tests raising VertexNotExistsException when the ending vertex does not exist."""
        with pytest.raises(VertexNotExistsException):
            self.graph.add_edge("A", "Z")

    # --- Failure Scenarios: Duplicates ---

    def test_add_edge_duplicated_edge(self):
        """Tests raising EdgeDuplicatedException when attempting to add the same edge twice."""
        # First successful addition
        self.graph.add_edge("A", "B")
        # Second attempt (should fail)
        with pytest.raises(EdgeDuplicatedException):
            self.graph.add_edge("A", "B")

    def test_add_edge_duplicated_edge_with_name(self):
        """Tests that adding the same edge with a name still results in duplication error."""
        self.graph.add_edge("A", "B")
        # Even if we provide a different name, if the underlying structure matches, it should fail.
        # Assuming SimpleEdge equality comparison relies on vertices, not just names.
        with pytest.raises(EdgeDuplicatedException):
            self.graph.add_edge("A", "B", name="new_name")
