import pytest
from py_graph_t.Graph import Graph

def test_num_edges_empty_graph():
    """
    Tests that num_edges returns 0 when the graph is initialized with no edges.
    """
    g = Graph()
    assert g.num_edges() == 0

def test_num_edges_some_edges():
    """
    Tests that num_edges correctly counts a small, non-zero number of edges.
    """
    g = Graph()
    # Simulate adding 3 edges
    g.edges.append(1)
    g.edges.append(2)
    g.edges.append(3)

    assert g.num_edges() == 3

def test_num_edges_many_edges():
    """
    Tests that num_edges accurately counts a large number of edges.
    """
    g = Graph()
    # Simulate adding 100 edges
    for _ in range(100):
        g.edges.append(None)

    assert g.num_edges() == 100

def test_num_edges_zero_after_deletion_conceptually():
    """
    Tests the state after all edges have conceptually been 'removed'
    (though the method only counts the list length).
    """
    g = Graph()
    # Add some edges
    g.edges.append(1)
    g.edges.append(2)

    # Simulate emptying the edge list
    g.edges.clear()

    assert g.num_edges() == 0
