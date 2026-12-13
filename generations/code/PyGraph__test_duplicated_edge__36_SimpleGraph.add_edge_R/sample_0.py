import pytest
from py_graph_t.SimpleGraph import SimpleGraph
from py_graph_t.edges.SimpleEdge import SimpleEdge
from py_graph_t.vertex.SimpleVertex import SimpleVertex
from py_graph_t.exceptions.SimpleGraphException import (
    LoopDetectedException,
    VertexNotExistsException,
    EdgeDuplicatedException
)

@pytest.fixture
def setup_graph():
    """Fixture providing a simple graph with 'a', 'b', 'c' vertices."""
    g = SimpleGraph()
    # Manually set up the internal state to mimic a functional graph
    # Note: In a real project, add_vertex would be used, but since we are testing
    # the graph object itself, we ensure the vertices dictionary is populated.
    g.vertices = {
        "a": SimpleVertex("a"),
        "b": SimpleVertex("b"),
        "c": SimpleVertex("c"),
    }
    g.edges = []
    return g

@pytest.fixture
def graph_with_existing_edge(setup_graph):
    """Fixture providing a graph with one existing edge."""
    g = setup_graph()
    # Manually create an edge for testing duplication
    edge = SimpleEdge(vertex_a=g.vertices["a"], vertex_b=g.vertices["b"])
    g.edges.append(edge)
    return g

class TestSimpleGraphAddEdge:
    
    # --- Success Cases ---

    def test_add_edge_success_no_name(self, setup_graph):
        """Test adding an edge successfully without a name."""
        result = setup_graph.add_edge("a", "b")
        
        # Check internal state
        assert len(setup_graph.edges) == 1
        new_edge = setup_graph.edges[0]
        assert new_edge.vertex_a == setup_graph.vertices["a"]
        assert new_edge.vertex_b == setup_graph.vertices["b"]
        assert new_edge.name is None

        # Check return value (assuming show_edge returns a representation)
        # We check if the result contains the vertex identifiers
        assert str(result) in ["a -> b", "a -> b (None)"] # Depending on the exact implementation of show_edge

    def test_add_edge_success_with_name(self, setup_graph):
        """Test adding an edge successfully with a specific name."""
        name = "s"
        result = setup_graph.add_edge("a", "c", name=name)

        # Check internal state
        assert len(setup_graph.edges) == 1
        new_edge = setup_graph.edges[0]
        assert new_edge.name == name
        assert new_edge.vertex_a == setup_graph.vertices["a"]
        assert new_edge.vertex_b == setup_graph.vertices["c"]

        # Check return value
        assert str(result) == "a -> c (s)"


    # --- Failure Cases: Vertex Not Exists ---

    def test_add_edge_vertex_a_not_found(self, setup_graph):
        """Test raising VertexNotExistsException if value_a does not exist."""
        with pytest.raises(VertexNotExistsException):
            setup_graph.add_edge("z", "a")

    def test_add_edge_vertex_b_not_found(self, setup_graph):
        """Test raising VertexNotExistsException if value_b does not exist."""
        with pytest.raises(VertexNotExistsException):
            setup_graph.add_edge("a", "z")

    def test_add_edge_both_vertices_not_found(self, setup_graph):
        """Test raising VertexNotExistsException if neither vertex exists."""
        with pytest.raises(VertexNotExistsException):
            setup_graph.add_edge("z1", "z2")


    # --- Failure Cases: Self Loop ---

    def test_add_edge_self_loop_detected(self, setup_graph):
        """Test raising LoopDetectedException when value_a == value_b."""
        with pytest.raises(LoopDetectedException):
            setup_graph.add_edge("a", "a")
            
    # --- Failure Cases: Duplicated Edge ---

    def test_add_edge_duplicate_edge_detected(self, graph_with_existing_edge):
        """Test raising EdgeDuplicatedException if the exact edge already exists."""
        # The fixture already has an edge between 'a' and 'b'.
        with pytest.raises(EdgeDuplicatedException):
            graph_with_existing_edge.add_edge("a", "b", name="new_name")
        
        # Verify no new edge was added
        assert len(graph_with_existing_edge.edges) == 1

    # --- Edge Case: Edge existence check robustness (Testing the internal mechanism) ---
    # Note: The current implementation of `if new_edge in self.edges:` relies on
    # SimpleEdge's __eq__ method. This test confirms the logic holds.

    def test_add_edge_duplicate_edge_with_different_name(self, graph_with_existing_edge):
        """
        If the edge exists (a->b), attempting to add it again, even with a different name,
        should still raise EdgeDuplicatedException based on the current code's reliance
        on object equality.
        """
        # The existing edge was created without a name (in the fixture setup).
        # The test ensures that adding the same pair again fails.
        with pytest.raises(EdgeDuplicatedException):
            graph_with_existing_edge.add_edge("a", "b", name="test_name")
