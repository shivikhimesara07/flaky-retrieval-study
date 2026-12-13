import pytest
from py_graph_t.Graph import Graph

@pytest.fixture
def empty_graph():
    """Fixture to provide a fresh, empty Graph instance."""
    return Graph()

@pytest.fixture
def graph_with_edges():
    """Fixture to provide a Graph instance with pre-defined edges."""
    g = Graph()
    # Add 3 edges
    g.edges = [('a', 'b'), ('c', 'd'), ('e', 'f')]
    return g

def test_num_edges_empty_graph(empty_graph):
    """
    Test that num_edges returns 0 when the graph has no edges.
    """
    assert empty_graph.num_edges() == 0

def test_num_edges_with_known_edges(graph_with_edges):
    """
    Test that num_edges returns the correct count when edges are present.
    """
    assert graph_with_edges.num_edges() == 3

def test_num_edges_after_adding_edges(empty_graph):
    """
    Test that num_edges correctly counts edges after dynamic addition.
    """
    g = empty_graph
    g.edges.append('edge1')
    assert g.num_edges() == 1
    
    g.edges.append('edge2')
    g.edges.append('edge3')
    assert g.num_edges() == 3

def test_num_edges_zero_length_list_edge_case():
    """
    Test case where the internal edges list exists but is explicitly empty.
    """
    g = Graph()
    # Manually ensure the edges list is empty, even if somehow modified elsewhere
    g.edges = []
    assert g.num_edges() == 0
