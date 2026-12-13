import pytest
from py_graph_t.Graph import Graph

def test_graph_num_vertex_empty():
    """
    Tests that num_vertex returns 0 for a newly initialized graph.
    """
    g = Graph()
    assert g.num_vertex() == 0

def test_graph_num_vertex_single_vertex():
    """
    Tests that num_vertex returns 1 when exactly one vertex is present.
    """
    g = Graph()
    # Manually simulate the addition of one vertex
    g.vertices = {1}
    assert g.num_vertex() == 1

def test_graph_num_vertex_multiple_vertices():
    """
    Tests that num_vertex returns the correct count when multiple vertices are present.
    """
    g = Graph()
    # Manually simulate the addition of 5 vertices
    g.vertices = {1, 2, 3, 4, 5}
    assert g.num_vertex() == 5

def test_graph_num_vertex_zero_vertices_after_modification():
    """
    Tests the scenario where the vertex set is explicitly emptied.
    """
    g = Graph()
    # Start with vertices
    g.vertices = {1, 2}
    assert g.num_vertex() == 2
    # Clear the vertices
    g.vertices = {}
    assert g.num_vertex() == 0
