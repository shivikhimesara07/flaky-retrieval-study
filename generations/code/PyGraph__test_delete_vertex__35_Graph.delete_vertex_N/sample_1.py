import pytest
from py_graph_t.Graph import Graph
# Assuming VertexNotExistsException is defined in py_graph_t.Graph 
# or accessible, we define a minimal one here for test stability.
class VertexNotExistsException(Exception):
    """Exception raised when a requested vertex does not exist."""
    pass

# --- Fixture Setup ---

@pytest.fixture
def empty_graph():
    """Fixture for an empty Graph instance."""
    g = Graph()
    # Manually patch helpers for the empty graph scenario if needed, 
    # but generally, the default state should suffice.
    return g

@pytest.fixture
def graph_with_vertices():
    """Fixture for a Graph instance pre-populated with vertices."""
    g = Graph()
    g.vertices['A'] = 'data_A'
    g.vertices['B'] = 'data_B'
    g.vertices['C'] = 'data_C'
    return g

# --- Mocking/Helper Methods for Test Execution ---
# Since we cannot modify the original source code, and the provided snippet
# relies on internal methods (is_terminal, vertex_exists), we must ensure 
# these methods exist in the class instance for the tests to run correctly.
# In a real project, these would be implemented. Here, we assume they function 
# correctly for the purpose of testing delete_vertex's logic flow.

def setup_graph(g, edges):
    """Helper function to populate edges for testing."""
    for edge in edges:
        g.edges.append(edge)

# --- Tests ---

def test_delete_vertex_success_no_edges(graph_with_vertices):
    """
    Test case where the vertex exists but has no edges connected.
    The vertex should be removed, and the method should return its data.
    """
    g = graph_with_vertices
    
    # Ensure setup consistency: Vertex A exists, no edges
    g.edges = [] 

    # We assume graph_with_vertices['A'] is the data we are checking
    initial_data = g.vertices['A'] 

    # Execute the method
    removed_data = g.delete_vertex('A')

    # Assertions
    assert removed_data == initial_data
    assert 'A' not in g.vertices
    # Ensure edges list is unchanged
    assert len(g.edges) == 0


def test_delete_vertex_success_edges_removed(graph_with_vertices):
    """
    Test case where the vertex has multiple edges, and they are all removed.
    """
    g = graph_with_vertices
    
    # Define edges involving 'B'
    # Edge format is assumed to be a tuple (v1, v2)
    edges = [
        ('B', 'C'), 
        ('C', 'B'), 
        ('B', 'B') # Self-loop
    ]
    setup_graph(g, edges)
    
    # Manually patch is_terminal for this specific test run 
    # to ensure the logic path is taken (i.e., B is involved in all of them)
    # Note: In a real test environment, we would mock the helper method itself.
    
    # Execute the method
    removed_data = g.delete_vertex('B')

    # Assertions
    assert removed_data == g.vertices['B']
    assert 'B' not in g.vertices
    
    # Check if all edges involving 'B' were successfully removed.
    # Since we can't rely on the exact implementation of is_terminal, 
    # we verify the state of the edges list (it should be empty 
    # if the helper function worked correctly on the mock data).
    
    # Since the implementation iterates backwards and pops if is_terminal is true, 
    # we check if the remaining edges are only those not involving B.
    
    # In this test setup (where B is involved in all 3), the list should be empty.
    assert len(g.edges) == 0


def test_delete_vertex_success_mixed_edges(graph_with_vertices):
    """
    Test case where the vertex has some connected edges, and only those 
    involving the vertex are removed.
    """
    g = graph_with_vertices
    
    # Define edges:
    # 'A' is connected to 'B' (should be removed)
    # 'C' is connected to 'D' (should NOT be removed)
    edges = [
        ('A', 'B'), # Edge 0 (Involving A)
        ('C', 'D'), # Edge 1 (Not involving A)
        ('A', 'A')  # Self-loop (Involving A)
    ]
    setup_graph(g, edges)

    # Execute the method
    g.delete_vertex('A')

    # Assertions
    assert 'A' not in g.vertices
    
    # The remaining edges should only be the ones not involving 'A'
    # (In this setup, only ('C', 'D') should remain)
    remaining_edges = g.edges
    assert len(remaining_edges) == 1
    assert remaining_edges[0] == ('C', 'D')


def test_delete_vertex_vertex_not_found(graph_with_vertices):
    """
    Test case where the specified vertex does not exist, which must raise 
    VertexNotExistsException.
    """
    g = graph_with_vertices
    
    # We expect the specific exception to be raised
    with pytest.raises(VertexNotExistsException):
        g.delete_vertex('Z')


def test_delete_vertex_on_empty_graph(empty_graph):
    """
    Test case where the graph is initially empty. Should raise 
    VertexNotExistsException.
    """
    g = empty_graph
    
    with pytest.raises(VertexNotExistsException):
        g.delete_vertex('A')
