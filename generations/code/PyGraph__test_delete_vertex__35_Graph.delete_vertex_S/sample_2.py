import pytest
from py_graph_t.Graph import Graph
from py_graph_t.edges.SimpleEdge import SimpleEdge
from py_graph_t.exceptions.SimpleGraphException import VertexNotExistsException

# Helper function to set up a minimal graph for specific tests
def setup_minimal_graph(vertices_data, edges_data):
    g = Graph()
    
    # Set vertices
    g.vertices = {v_id: v_obj for v_id in vertices_data}
    
    # Set edges
    g.edges = edges_data
    
    return g

@pytest.fixture
def isolated_vertex_graph():
    # Graph containing one isolated vertex 'a'
    g = Graph()
    g.vertices = {"a": object()}
    g.edges = []
    return g

@pytest.fixture
def fully_connected_graph():
    # Graph where 'a' is connected by multiple edges
    g = Graph()
    g.vertices = {"a": object(), "b": object()}
    
    # Edge 1: a -> b (simple)
    g.edges = [SimpleEdge(source="a", target="b", name="e1")]
    
    # Create a self-loop for 'a'
    g.edges.append(SimpleEdge(source="a", target="a", name="e2")) 
    
    return g

@pytest.fixture
def single_vertex_graph():
    # Graph containing only one vertex 'a'
    g = Graph()
    g.vertices = {"a": object()}
    g.edges = []
    return g


class TestGraphDeleteVertex:
    """Tests for Graph.delete_vertex()"""

    def test_delete_vertex_raises_exception_if_not_found(self, fully_connected_graph):
        """
        When deleting a vertex that does not exist, VertexNotExistsException is raised.
        """
        with pytest.raises(VertexNotExistsException):
            fully_connected_graph.delete_vertex("z")

    def test_delete_isolated_vertex_success(self, isolated_vertex_graph):
        """
        If the vertex has no connected edges, it should be removed, and edges should be unchanged.
        """
        g = isolated_vertex_graph
        initial_edges = list(g.edges)
        
        # Perform deletion
        deleted_vertex = g.delete_vertex("a")
        
        # Assertions
        assert "a" not in g.vertices
        assert g.edges == initial_edges
        assert deleted_vertex is not None
        # We can't assert the exact object return, but we know it was the vertex object
        assert g.num_vertices() == 0

    def test_delete_vertex_removes_all_connected_edges(self, fully_connected_graph):
        """
        The vertex and all incident edges (simple and self-loops) must be removed.
        """
        g = fully_connected_graph
        initial_edges_count = len(g.edges) # Should be 2
        
        # Perform deletion
        deleted_vertex = g.delete_vertex("a")
        
        # Assertions
        assert "a" not in g.vertices
        assert g.num_vertices() == 1 # Only 'b' remains
        assert g.num_edges() == 0
        assert deleted_vertex is not None

    def test_delete_single_vertex_graph_results_in_empty_graph(self, single_vertex_graph):
        """
        If the graph only contained one vertex, deleting it should result in an empty graph.
        """
        g = single_vertex_graph
        
        # Perform deletion
        g.delete_vertex("a")
        
        # Assertions
        assert len(g.vertices) == 0
        assert len(g.edges) == 0

    def test_delete_vertex_preserves_other_vertices(self, fully_connected_graph):
        """
        Ensure that vertices not connected to the deleted vertex remain intact.
        """
        g = fully_connected_graph
        
        # Delete 'a'
        g.delete_vertex("a")
        
        # Check if 'b' still exists
        assert "b" in g.vertices
        # Check that the remaining vertex object is still the same
        assert g.vertices["b"] is fully_connected_graph.vertices["b"]

    def test_delete_vertex_handles_complex_edge_removal(self):
        """
        Test a scenario where deleting a vertex requires careful iteration and removal of multiple edges 
        (including edges where the target might be deleted, requiring proper indexing).
        """
        # V1 is the target for deletion
        v1 = object()
        v2 = object()
        v3 = object()
        
        # E1: v1 -> v2 (must be removed)
        e1 = SimpleEdge(source="v1", target="v2", name="e1")
        # E2: v3 -> v1 (must be removed)
        e2 = SimpleEdge(source="v3", target="v1", name="e2")
        # E3: v1 -> v1 (self-loop, must be removed)
        e3 = SimpleEdge(source="v1", target="v1", name="e3")
        # E4: v2 -> v3 (must remain)
        e4 = SimpleEdge(source="v2", target="v3", name="e4")
        
        # Setup graph where the edges are in a mixed order
        g = Graph()
        g.vertices = {"v1": v1, "v2": v2, "v3": v3}
        g.edges = [e1, e4, e2, e3] # Order is crucial for the backward iteration logic
        
        # Manually set mock methods needed for the test to run the function
        g.num_vertices = lambda: len(g.vertices)
        g.num_edges = lambda: len(g.edges)
        g.vertex_exists = lambda v: v in g.vertices
        g.is_terminal = lambda edge, value: value in (edge.source, edge.target)

        # Delete v1
        deleted_v1 = g.delete_vertex("v1")

        # Assertions
        assert v1 not in g.vertices
        assert g.num_edges() == 1 # Only E4 remains
        assert g.edges[0] is e4
        assert deleted_v1 is v1
