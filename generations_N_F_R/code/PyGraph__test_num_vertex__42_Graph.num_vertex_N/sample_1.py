import pytest
from py_graph_t.Graph import Graph

def test_num_vertex_empty_graph():
    """
    Tests that num_vertex returns 0 when the graph is initialized without any vertices.
    """
    graph = Graph()
    assert graph.num_vertex() == 0

def test_num_vertex_single_vertex():
    """
    Tests that num_vertex returns 1 when exactly one vertex exists.
    """
    graph = Graph()
    # Manually set the state to simulate adding one vertex
    graph.vertices = {1}
    assert graph.num_vertex() == 1

def test_num_vertex_multiple_vertices():
    """
    Tests that num_vertex correctly counts a predefined number of vertices.
    """
    graph = Graph()
    # Manually set the state to simulate adding multiple vertices
    graph.vertices = {1, 2, 3, 4, 5}
    assert graph.num_vertex() == 5

def test_num_vertex_after_addition():
    """
    Tests that the count increases correctly when vertices are conceptually added.
    (Simulating a state change)
    """
    graph = Graph()
    # Start with 2 vertices
    graph.vertices = {1, 2}
    assert graph.num_vertex() == 2

    # Simulate adding one more vertex
    graph.vertices.add(3)
    assert graph.num_vertex() == 3

def test_num_vertex_after_removal():
    """
    Tests that the count decreases correctly when vertices are conceptually removed.
    (Simulating a state change)
    """
    graph = Graph()
    # Start with 3 vertices
    graph.vertices = {1, 2, 3}
    assert graph.num_vertex() == 3

    # Simulate removing one vertex
    graph.vertices.pop()
    assert graph.num_vertex() == 2
