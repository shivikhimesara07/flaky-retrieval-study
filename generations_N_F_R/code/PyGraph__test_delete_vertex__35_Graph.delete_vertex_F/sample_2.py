import pytest
from py_graph_t.Graph import Graph
from py_graph_t.exceptions.VertexNotExistsException import VertexNotExistsException

# We must assume the Graph object structure includes necessary setup methods 
# like self.vertex_exists() and self.is_terminal() for these tests to run successfully.

@pytest.fixture
def setup_graph():
    """Fixture to set up a graph state for testing."""
    g = Graph()
    
    # Simulate adding vertices (needed for vertex_exists to pass)
    g.vertices['a'] = "Vértice a"
    g.vertices['b'] = "Vértice b"
    g.vertices['c'] = "Vértice c"
    
    # Simulate edges (assuming edges are tuples/objects that are checked by is_terminal)
    # Edge structure assumed: (node1_value, node2_value)
    g.edges.append(('a', 'b'))
    g.edges.append(('b', 'c'))
    g.edges.append(('a', 'c'))
    
    # Set up a state where one vertex is isolated (for Test 1)
    g_isolated = Graph()
    g_isolated.vertices['d'] = "Vértice d"
    
    return g, g_isolated


class TestGraphDeleteVertex:
    
    def test_delete_vertex_no_edges_connected(self, setup_graph):
        """Test case where the vertex exists but has no connected edges."""
        graph, _ = setup_graph
        
        # Setup: Add an isolated vertex 'd'
        isolated_graph = graph
        isolated_graph.vertices['d'] = "Vértice d"
        
        initial_edge_count = len(isolated_graph.edges)
        
        # Action
        vertex_data = isolated_graph.delete_vertex('d')
        
        # Assertions
        assert 'd' not in isolated_graph.vertices
        assert len(isolated_graph.vertices) == 2
        # Check that the edges list size remained unchanged
        assert len(isolated_graph.edges) == initial_edge_count
        # Check the return value
        assert str(vertex_data) == "Vértice d"

    def test_delete_vertex_with_multiple_connected_edges(self, setup_graph):
        """Test case where the vertex is connected to multiple edges."""
        graph, _ = setup_graph
        
        initial_edge_count = len(graph.edges)
        
        # Action: Delete 'a', which is connected to 'b' and 'c'
        vertex_data = graph.delete_vertex('a')
        
        # Assertions
        assert 'a' not in graph.vertices
        assert len(graph.vertices) == 2
        
        # Check that edges connected to 'a' were removed
        # Original: ('a', 'b'), ('b', 'c'), ('a', 'c'). 3 edges.
        # Expected remaining: ('b', 'c'). 1 edge.
        assert len(graph.edges) == 1
        
        # Check the return value
        assert str(vertex_data) == "Vértice a"

    def test_delete_vertex_removes_all_edges(self, setup_graph):
        """Test case where the vertex is connected to all edges and all edges are removed."""
        # Setup a graph with only two vertices and one edge, then delete one of them
        graph = Graph()
        graph.vertices['a'] = "Vértice a"
        graph.vertices['b'] = "Vértice b"
        graph.edges.append(('a', 'b'))
        
        # Action: Delete 'a'
        graph.delete_vertex('a')
        
        # Assertions
        assert 'a' not in graph.vertices
        # Check that the single remaining edge was removed
        assert len(graph.edges) == 0

    def test_delete_vertex_raises_exception_if_not_found(self, setup_graph):
        """Test case where the vertex does not exist."""
        graph, _ = setup_graph
        
        # Action & Assertion
        with pytest.raises(VertexNotExistsException):
            graph.delete_vertex("z")
        
        # Ensure the graph state did not change
        assert len(graph.vertices) == 3
        assert len(graph.edges) == 3

    def test_delete_last_vertex_empties_graph(self, setup_graph):
        """Test case where deleting the last vertex results in an empty graph."""
        graph = Graph()
        graph.vertices['a'] = "Vértice a"
        
        # Action
        graph.delete_vertex('a')
        
        # Assertions
        assert len(graph.vertices) == 0
        assert len(graph.edges) == 0
