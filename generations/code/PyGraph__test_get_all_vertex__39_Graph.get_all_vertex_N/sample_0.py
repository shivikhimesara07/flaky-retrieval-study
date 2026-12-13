import pytest
from py_graph_t.Graph import Graph

def test_get_all_vertex_empty_graph():
    """
    Tests that get_all_vertex returns an empty dictionary when the graph has no vertices.
    """
    graph = Graph()
    vertices = graph.get_all_vertex()
    
    # Check if the returned object is a dictionary
    assert isinstance(vertices, dict)
    
    # Check if the dictionary is empty
    assert vertices == {}
    assert len(vertices) == 0

def test_get_all_vertex_populated_graph():
    """
    Tests that get_all_vertex returns the correct dictionary when the graph has vertices.
    """
    graph = Graph()
    
    # Manually populate the internal state for testing purposes
    initial_vertices = {"A": 1, "B": 2, "C": 3}
    graph.vertices = initial_vertices
    
    expected_vertices = {"A": 1, "B": 2, "C": 3}
    
    actual_vertices = graph.get_all_vertex()
    
    # Check if the returned content matches the expected content
    assert actual_vertices == expected_vertices
    assert actual_vertices is graph.vertices # Ensure it returns the internal reference

def test_get_all_vertex_returns_reference_not_copy():
    """
    Tests the specific implementation detail: get_all_vertex returns a reference 
    to the internal dictionary, meaning modifications through the returned object 
    will affect the graph's internal state.
    """
    graph = Graph()
    
    # Setup initial vertices
    graph.vertices = {"V1": "data"}
    
    # Get the reference
    vertices_ref = graph.get_all_vertex()
    
    # Modify the returned reference
    vertices_ref["V2"] = "new_data"
    
    # Verify that the internal state of the graph was changed
    assert graph.get_all_vertex() == {"V1": "data", "V2": "new_data"}
    assert len(graph.vertices) == 2
