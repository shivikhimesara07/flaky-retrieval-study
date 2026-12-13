import pytest
from py_graph_t.Graph import Graph
from py_graph_t.exceptions.SimpleGraphException import VertexNotExistsException

# Note: Since we do not have the full implementation of add_vertex/add_edge,
# we must assume they function as intended to set up the graph state.
# The provided context implies these methods exist on the Graph class.

@pytest.fixture
def graph_with_edges():
    """Fixture for a graph with multiple vertices and edges."""
    g = Graph()
    # Simulate setup that would typically be done by helper methods
    g.vertices = {"a": "Vértice a", "b": "Vértice b", "c": "Vértice c"}
    
    # Simulate edges: (a, b, name="s"), (b, c, name="t"), (a, a, name="d")
    # We manually construct the edges list to ensure test predictability
    # In a real scenario, these would be SimpleEdge objects.
    # For testing the *deletion* logic, we only need the structure.
    
    # Edges:
    # 0: (a, b) - terminates at b
    # 1: (b, c) - terminates at c
    # 2: (a, a) - self loop
    g.edges = [
        # Assume these objects implement the necessary structure for is_terminal
        type('SimpleEdge', (object,), {'source': 'a', 'target': 'b', 'name': 's'})(),
        type('SimpleEdge', (object,), {'source': 'b', 'target': 'c', 'name': 't'})(),
        type('SimpleEdge', (object,), {'source': 'a', 'target': 'a', 'name': 'd'})()
    ]
    return g

@pytest.fixture
def graph_with_isolated_vertex():
    """Fixture for a graph where one vertex has no incident edges."""
    g = Graph()
    g.vertices = {"a": "Vértice a", "b": "Vértice b"}
    # Only one edge exists, connected to 'a'
    g.edges = [
        type('SimpleEdge', (object,), {'source': 'a', 'target': 'a', 'name': 'd'})()
    ]
    return g


def test_delete_vertex_success_removes_vertex_and_edges(graph_with_edges):
    """
    Test that deleting a vertex removes the vertex from the internal dictionary
    and correctly removes all associated edges.
    We target 'a', which is involved in 3 edges.
    """
    g = graph_with_edges
    
    # Pre-conditions
    initial_vertices_count = len(g.vertices)
    initial_edges_count = len(g.edges)
    
    # Perform the deletion
    deleted_value = g.delete_vertex("a")

    # Assertions
    assert deleted_value == "Vértice a"
    
    # 1. Vertex must be removed
    assert "a" not in g.vertices
    assert len(g.vertices) == initial_vertices_count - 1
    
    # 2. All edges connected to 'a' (which is all of them in this setup) must be removed
    assert len(g.edges) == 0
    
    # 3. The remaining vertices should still exist
    assert "b" in g.vertices
    assert "c" in g.vertices


def test_delete_vertex_handles_isolated_vertex(graph_with_isolated_vertex):
    """
    Test deleting a vertex that is involved in an edge, but where the deletion
    mechanism successfully handles the edge removal.
    We target 'b', which is involved in 0 edges in this specific setup.
    """
    g = graph_with_isolated_vertex
    
    # Modify the setup slightly to test a vertex with no edges
    # (The fixture currently has 'a' with edges and 'b' isolated)
    
    # Delete the isolated vertex 'b'
    deleted_value = g.delete_vertex("b")

    # Assertions
    assert deleted_value == "Vértice b"
    
    # 1. Vertex must be removed
    assert "b" not in g.vertices
    
    # 2. The edge count must remain unchanged (since 'b' was isolated)
    assert len(g.edges) == 1 
    
    # 3. The remaining vertex ('a') should exist
    assert "a" in g.vertices


def test_delete_vertex_raises_exception_if_vertex_does_not_exist():
    """
    Test that calling delete_vertex with a non-existent value raises VertexNotExistsException.
    """
    g = Graph()
    g.vertices = {"a": "Vértice a"}
    
    with pytest.raises(VertexNotExistsException):
        g.delete_vertex("z")
