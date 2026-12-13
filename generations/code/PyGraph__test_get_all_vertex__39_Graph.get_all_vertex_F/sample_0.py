import pytest
from py_graph_t.Graph import Graph

@pytest.fixture
def empty_graph():
    """Fixture for a graph with no vertices."""
    g = Graph()
    return g

@pytest.fixture
def populated_graph():
    """Fixture for a graph with several vertices."""
    g = Graph()
    # Simulate adding vertices
    g.vertices['a'] = 'Vertex a'
    g.vertices['b'] = 'Vertex b'
    g.vertices[123] = 'Vertex 123'
    return g

def test_get_all_vertex_returns_empty_dict_when_no_vertices(empty_graph):
    """
    Test that get_all_vertex returns an empty dictionary when the graph is empty.
    """
    vertices = empty_graph.get_all_vertex()
    assert isinstance(vertices, dict)
    assert vertices == {}
    assert len(vertices) == 0

def test_get_all_vertex_returns_all_vertices_dictionary(populated_graph):
    """
    Test that get_all_vertex returns the full dictionary of vertices.
    """
    expected_vertices = {
        'a': 'Vertex a',
        'b': 'Vertex b',
        123: 'Vertex 123'
    }
    
    vertices = populated_graph.get_all_vertex()
    
    assert isinstance(vertices, dict)
    assert vertices == expected_vertices
    assert len(vertices) == 3

def test_get_all_vertex_content_integrity(empty_graph):
    """
    Test that the returned dictionary is the actual internal state (identity check).
    Note: While returning a reference might be a design choice, we test the contract: it returns the dictionary.
    """
    vertices1 = empty_graph.get_all_vertex()
    vertices2 = empty_graph.get_all_vertex()
    
    # Check that the returned objects are the same instance (implementation detail, but useful for strict unit tests)
    assert vertices1 is vertices2

def test_get_all_vertex_handles_mixed_key_types():
    """
    Test that vertices can be added with different key types (e.g., strings and integers).
    """
    g = Graph()
    g.vertices['string_key'] = 'Value'
    g.vertices[1] = 'Value 2'
    
    vertices = g.get_all_vertex()
    
    assert len(vertices) == 2
    assert 'string_key' in vertices
    assert 1 in vertices
    assert vertices['string_key'] == 'Value'
