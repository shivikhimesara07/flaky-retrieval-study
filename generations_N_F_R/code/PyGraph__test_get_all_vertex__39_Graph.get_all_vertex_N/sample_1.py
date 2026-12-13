import pytest
from py_graph_t.Graph import Graph

def test_get_all_vertex_empty_graph():
    """
    Tests that get_all_vertex returns an empty dictionary when the graph is initialized empty.
    """
    g = Graph()
    vertices = g.get_all_vertex()
    
    assert isinstance(vertices, dict)
    assert vertices == {}
    assert len(vertices) == 0

def test_get_all_vertex_populated_graph():
    """
    Tests that get_all_vertex returns the dictionary containing all defined vertices.
    """
    g = Graph()
    # Simulate adding vertices (assuming a mechanism exists to populate self.vertices)
    g.vertices = {1: {'x': 10, 'y': 20}, 2: {'x': 30, 'y': 40}}
    
    vertices = g.get_all_vertex()
    
    assert isinstance(vertices, dict)
    assert len(vertices) == 2
    assert 1 in vertices
    assert 2 in vertices
    assert vertices[1] == {'x': 10, 'y': 20}

def test_get_all_vertex_returns_reference_of_internal_storage():
    """
    Tests that the method returns a reference to the internal self.vertices dictionary,
    and modifying the returned object affects the graph's internal state.
    (This is often an unintended side effect in getter methods, but necessary to test given the implementation).
    """
    g = Graph()
    # Initialize vertices
    g.vertices = {1: 'v1'}
    
    # Get the reference
    returned_vertices = g.get_all_vertex()
    
    # Modify the returned object
    returned_vertices[3] = 'v3'
    
    # Check if the graph's internal state changed
    assert 3 in g.vertices
    assert len(g.vertices) == 2
