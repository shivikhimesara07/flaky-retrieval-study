import pytest
from py_graph_t.Graph import Graph

def test_num_vertex_empty_graph():
    """
    Test case where the graph is initialized and contains no vertices.
    """
    g = Graph()
    assert g.num_vertex() == 0

def test_num_vertex_graph_with_some_vertices():
    """
    Test case where vertices have been added to the graph.
    """
    g = Graph()
    # Simulate adding 5 vertices by modifying the internal state
    g.vertices = {1, 2, 3, 4, 5}
    assert g.num_vertex() == 5

def test_num_vertex_graph_with_zero_vertices_explicit():
    """
    Test case to ensure that even if the structure is manipulated, 
    if the dictionary is empty, the count is 0.
    """
    g = Graph()
    g.vertices = {}
    assert g.num_vertex() == 0

def test_num_vertex_consistency_after_edge_addition():
    """
    Test case to ensure that adding edges does not affect the vertex count.
    """
    g = Graph()
    # Initialize with 3 vertices
    g.vertices = {10, 20, 30}
    
    # Simulate adding an edge (which only modifies g.edges, not g.vertices)
    g.edges = [(10, 20)]
    
    # Check the count remains 3
    assert g.num_vertex() == 3

    # Simulate adding more edges
    g.edges.append((20, 30))
    assert g.num_vertex() == 3
