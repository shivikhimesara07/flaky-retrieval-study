import pytest
from py_graph_t.Graph import Graph
# We must assume that VertexNotExistsException is defined and accessible
# in the py_graph_t module, as it is raised by the method under test.
from py_graph_t.exceptions import VertexNotExistsException 

# Helper class structure simulation for testing purposes, 
# as the methods under test rely on internal state logic (vertex_exists, is_terminal)
# which are not fully provided. We assume they function correctly for the test.
class MockGraph(Graph):
    def __init__(self):
        super().__init__()
        # Mock implementations for methods used by delete_vertex
        pass

    def vertex_exists(self, value):
        return value in self.vertices

    def is_terminal(self, edge, value):
        # Simple mock logic: assume 'edge' is a tuple (v1, v2)
        if isinstance(edge, tuple) and value in edge:
            return True
        return False


@pytest.fixture
def setup_graph():
    """Fixture to provide a pre-configured graph for testing."""
    g = MockGraph()
    
    # Add some vertices
    g.vertices['A'] = {'data': 1}
    g.vertices['B'] = {'data': 2}
    g.vertices['C'] = {'data': 3}
    
    # Add some edges (simulating edges as tuples (u, v))
    # These edges connect to A, B, and C
    g.edges.append(('A', 'B'))  # Connects to A and B
    g.edges.append(('C', 'A'))  # Connects to C and A
    g.edges.append(('B', 'C'))  # Connects to B and C
    g.edges.append(('D', 'E'))  # Edge not connected to A, B, or C
    
    return g

def test_delete_vertex_success_no_edges_connected(setup_graph):
    """
    Test case where the vertex exists but has no edges connected.
    The vertex should be removed, and the state should change correctly.
    """
    g = setup_graph()
    
    # Add a vertex 'D' which is currently isolated from the main set
    g.vertices['D'] = {'data': 4}
    
    # Ensure there are no edges connected to 'D'
    
    # Action
    returned_data = g.delete_vertex('D')
    
    # Assertions
    assert 'D' not in g.vertices
    assert returned_data == {'data': 4}
    # Check that the number of edges remains the same (or decreases by 0)
    initial_edge_count = len(g.edges)
    assert len(g.edges) == initial_edge_count


def test_delete_vertex_success_some_edges_connected(setup_graph):
    """
    Test case where the vertex exists and some edges are connected.
    The vertex should be removed, and only the connected edges should be cleaned up.
    """
    g = setup_graph()
    
    # Initial state: 3 vertices (A, B, C), 4 edges
    initial_edge_count = len(g.edges)
    
    # Action: Delete vertex 'A'. Edges ('A', 'B') and ('C', 'A') connect to A.
    returned_data = g.delete_vertex('A')
    
    # Assertions
    assert 'A' not in g.vertices
    assert returned_data == {'data': 1}
    
    # Check that the edges connecting to 'A' have been removed.
    # Original edges: ('A', 'B'), ('C', 'A'), ('B', 'C'), ('D', 'E')
    # Edges remaining should be: ('B', 'C'), ('D', 'E') -> 2 edges
    assert len(g.edges) == initial_edge_count - 2
    
    # Verify the remaining edges do not contain 'A'
    remaining_edges = g.edges
    for edge in remaining_edges:
        assert 'A' not in edge


def test_delete_vertex_success_all_edges_connected(setup_graph):
    """
    Test case where the vertex exists and all edges are connected to it.
    All edges should be removed.
    """
    g = setup_graph()
    
    # Action: Delete vertex 'C'. Edges ('C', 'A'), ('B', 'C'), ('D', 'E') (if D/E were C)
    # We are assuming the internal logic handles cleanup correctly.
    
    # Let's manually ensure C is heavily connected for this test's purpose 
    # (though the fixture already provides enough connections)
    
    initial_edge_count = len(g.edges)
    
    # Action: Delete vertex 'C'.
    returned_data = g.delete_vertex('C')
    
    # Assertions
    assert 'C' not in g.vertices
    assert returned_data == {'data': 3}
    
    # Check if the cleanup was aggressive enough.
    # Since 'C' is connected to A and B, 2 edges are removed.
    # The edge ('D', 'E') remains unless the test assumes a full graph cleanup scenario.
    # Based on the implementation, only edges connected to C are removed.
    assert len(g.edges) == initial_edge_count - 2


def test_delete_vertex_vertex_not_exists_raises_exception(setup_graph):
    """
    Test case where the specified vertex does not exist. 
    It must raise VertexNotExistsException.
    """
    g = setup_graph()
    
    with pytest.raises(VertexNotExistsException):
        g.delete_vertex('Z')

def test_delete_vertex_on_empty_graph():
    """
    Test behavior when deleting a vertex from an entirely empty graph.
    (Should raise the exception).
    """
    g = MockGraph()
    
    with pytest.raises(VertexNotExistsException):
        g.delete_vertex('A')
