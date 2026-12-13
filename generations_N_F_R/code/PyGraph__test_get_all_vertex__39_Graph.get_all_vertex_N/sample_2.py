import pytest
from py_graph_t.Graph import Graph

def test_get_all_vertex_empty_graph():
    """
    Test that get_all_vertex returns an empty dictionary when no vertices have been added.
    """
    graph = Graph()
    vertices = graph.get_all_vertex()
    
    # 1. Check the content
    assert vertices == {}
    # 2. Check the type
    assert isinstance(vertices, dict)

def test_get_all_vertex_with_vertices_added():
    """
    Test that get_all_vertex returns all vertices when they have been added.
    (We simulate the state where self.vertices is populated).
    """
    graph = Graph()
    
    # Simulate adding vertices
    # Note: In a real scenario, this would happen via a method like graph.add_vertex('A')
    # Here we directly manipulate the internal state for testing the getter.
    graph.vertices = {
        'A': {'x': 1, 'y': 2},
        'B': {'x': 3, 'y': 4}
    }

    expected_vertices = {
        'A': {'x': 1, 'y': 2},
        'B': {'x': 3, 'y': 4}
    }
    
    actual_vertices = graph.get_all_vertex()
    
    # 1. Check the content
    assert actual_vertices == expected_vertices
    # 2. Check the type
    assert isinstance(actual_vertices, dict)

def test_get_all_vertex_returns_a_dictionary():
    """
    Test that the return type of get_all_vertex is always a dictionary.
    """
    graph = Graph()
    
    # Test case 1: Empty
    assert isinstance(graph.get_all_vertex(), dict)
    
    # Test case 2: Populated
    graph.vertices = {'C': 'data'}
    assert isinstance(graph.get_all_vertex(), dict)
