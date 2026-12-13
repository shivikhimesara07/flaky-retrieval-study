import pytest
from py_graph_t.Graph import Graph
# Assuming necessary methods like add_vertex and delete_vertex exist on Graph
# for these tests to function, based on the provided test examples.

@pytest.fixture
def empty_graph():
    """Fixture for a completely initialized, empty graph."""
    g = Graph()
    return g

@pytest.fixture
def populated_graph(empty_graph):
    """Fixture for a graph with multiple vertices."""
    g = empty_graph
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_vertex("C")
    return g

def test_num_vertex_empty_graph(empty_graph):
    """
    Test that num_vertex returns 0 when the graph is initialized empty.
    """
    assert empty_graph.num_vertex() == 0

def test_num_vertex_after_adding_vertices(populated_graph):
    """
    Test the count after initial population.
    """
    # populated_graph already has 3 vertices from the fixture setup
    assert populated_graph.num_vertex() == 3

def test_num_vertex_after_adding_more_vertices(populated_graph):
    """
    Test that num_vertex correctly increments after adding more vertices.
    """
    # Start with 3 vertices
    assert populated_graph.num_vertex() == 3
    
    # Add two more vertices
    populated_graph.add_vertex("D")
    populated_graph.add_vertex("E")
    
    # Should now have 5 vertices
    assert populated_graph.num_vertex() == 5

def test_num_vertex_after_deleting_vertices(populated_graph):
    """
    Test that num_vertex correctly decrements after deleting vertices.
    """
    # Start with 3 vertices
    assert populated_graph.num_vertex() == 3

    # Delete one vertex
    populated_graph.delete_vertex("A")
    # Should now have 2 vertices
    assert populated_graph.num_vertex() == 2

    # Delete the remaining vertices
    populated_graph.delete_vertex("B")
    populated_graph.delete_vertex("C")
    # Should now have 0 vertices
    assert populated_graph.num_vertex() == 0

def test_num_vertex_invariants(empty_graph):
    """
    Test the state integrity: num_vertex must always be non-negative.
    """
    assert empty_graph.num_vertex() >= 0
    
    # Add some vertices
    empty_graph.add_vertex("X")
    assert empty_graph.num_vertex() >= 0
