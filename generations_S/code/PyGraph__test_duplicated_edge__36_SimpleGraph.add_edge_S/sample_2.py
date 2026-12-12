import pytest
from py_graph_t.SimpleGraph import SimpleGraph
from py_graph_t.edges.SimpleEdge import SimpleEdge
from py_graph_t.exceptions.SimpleGraphException import (
    LoopDetectedException,
    VertexNotExistsException,
    EdgeDuplicatedException
)

@pytest.fixture
def empty_graph():
    """Provides a clean, empty SimpleGraph instance."""
    g = SimpleGraph()
    # Ensure internal state is reset if the base Graph class has hidden state
    g.vertices = {}
    g.edges = []
    return g

@pytest.fixture
def populated_graph(empty_graph):
    """Provides a graph with vertices and a few edges."""
    g = empty_graph
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_vertex("C")
    
    # Add a standard edge
    g.add_edge("A", "B", name="AB")
    
    return g

class TestSimpleGraphAddEdge:

    # --- Success Cases ---

    def test_add_edge_success_with_name(self, empty_graph):
        """Test successful addition of an edge with a specified name."""
        # Setup
        v_a = empty_graph.add_vertex("a")
        v_b = empty_graph.add_vertex("b")
        edge_name = "test_edge"
        
        # Action
        result = empty_graph.add_edge("a", "b", name=edge_name)
        
        # Assertions
        assert len(empty_graph.edges) == 1
        added_edge = empty_graph.edges[0]
        assert added_edge.name == edge_name
        # Check that the return value (show_edge) is correct
        assert result == added_edge
        
    def test_add_edge_success_without_name(self, empty_graph):
        """Test successful addition of an edge when no name is provided."""
        # Setup
        empty_graph.add_vertex("x")
        empty_graph.add_vertex("y")
        
        # Action
        result = empty_graph.add_edge("x", "y")
        
        # Assertions
        assert len(empty_graph.edges) == 1
        added_edge = empty_graph.edges[0]
        assert added_edge.name is None
        # Check that the return value (show_edge) is correct
        assert result == added_edge

    def test_add_edge_appends_and_returns_correct_object(self, empty_graph):
        """Test that the method correctly appends the edge and returns it."""
        empty_graph.add_vertex("u")
        empty_graph.add_vertex("v")
        
        # Action
        result = empty_graph.add_edge("u", "v")
        
        # Assertion
        assert len(empty_graph.edges) == 1
        assert result is empty_graph.edges[0]

    # --- Failure Cases (Pre-checks) ---

    def test_add_edge_raises_loop_detected_exception_when_self_loop(self, empty_graph):
        """Test that adding an edge from a vertex to itself raises LoopDetectedException."""
        # Setup
        empty_graph.add_vertex("A")
        
        # Action & Assertion
        with pytest.raises(LoopDetectedException):
            empty_graph.add_edge("A", "A")
        
        # Verify no edge was added
        assert len(empty_graph.edges) == 0

    def test_add_edge_raises_vertex_not_exists_when_start_node_missing(self, empty_graph):
        """Test that adding an edge fails if the source vertex does not exist."""
        empty_graph.add_vertex("A")
        
        # Action & Assertion
        with pytest.raises(VertexNotExistsException):
            empty_graph.add_edge("Z", "A")
            
        # Verify no edge was added
        assert len(empty_graph.edges) == 0

    def test_add_edge_raises_vertex_not_exists_when_end_node_missing(self, empty_graph):
        """Test that adding an edge fails if the target vertex does not exist."""
        empty_graph.add_vertex("A")

        # Action & Assertion
        with pytest.raises(VertexNotExistsException):
            empty_graph.add_edge("A", "Z")

        # Verify no edge was added
        assert len(empty_graph.edges) == 0

    def test_add_edge_raises_vertex_not_exists_when_both_nodes_missing(self, empty_graph):
        """Test that adding an edge fails if both vertices do not exist."""
        # Action & Assertion
        with pytest.raises(VertexNotExistsException):
            empty_graph.add_edge("X", "Y")

        # Verify no edge was added
        assert len(empty_graph.edges) == 0


    # --- Failure Cases (Duplicate Edge) ---

    def test_add_edge_raises_edge_duplicated_exception(self, populated_graph):
        """
        Test that adding an identical edge (same vertices, same name) raises EdgeDuplicatedException.
        Note: The implementation relies on the edge object being in `self.edges`.
        """
        # Setup
        # A and B already exist, and 'AB' edge exists.
        
        # Action & Assertion
        with pytest.raises(EdgeDuplicatedException):
            populated_graph.add_edge("A", "B", name="AB")
        
        # Verify the edge count did not change
        assert len(populated_graph.edges) == 1
