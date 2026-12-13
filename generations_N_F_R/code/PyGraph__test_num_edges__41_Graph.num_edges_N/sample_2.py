import pytest
from py_graph_t.Graph import Graph

def test_num_edges_empty_graph():
    """
    Tests that num_edges returns 0 when the graph has no edges.
    """
    g = Graph()
    assert g.num_edges() == 0

def test_num_edges_with_some_edges():
    """
    Tests that num_edges correctly counts a small, non-zero number of edges.
    """
    g = Graph()
    # Manually adding edges to the internal list for testing purposes
    g.edges.append(1)
    g.edges.append(2)
    g.edges.append(3)
    
    assert g.num_edges() == 3

def test_num_edges_with_many_edges():
    """
    Tests that num_edges correctly counts a large number of edges.
    """
    g = Graph()
    # Adding 1000 edges
    g.edges.extend(range(1000))
    
    assert g.num_edges() == 1000

def test_num_edges_zero_edges_explicitly():
    """
    Tests the case where the graph is initialized but edges might be cleared (though not typical usage).
    """
    g = Graph()
    # Simulate a state where edges were added and then cleared
    g.edges.extend([1, 2])
    g.edges.clear()
    
    assert g.num_edges() == 0
