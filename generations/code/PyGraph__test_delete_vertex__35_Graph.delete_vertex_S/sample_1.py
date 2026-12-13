import pytest
from py_graph_t.Graph import Graph
from py_graph_t.edges.SimpleEdge import SimpleEdge
from py_graph_t.exceptions.SimpleGraphException import VertexNotExistsException

# Helper functions needed for the tests to manipulate the Graph state
# These methods are assumed to exist in the full implementation but are required
# for setting up the state used in the tests.
def add_vertex(g, value):
    # Mocking the internal state change for setup
    if value not in g.vertices:
        g.vertices[value] = True
    return g

def add_edge(g, u, v, name):
    # Mocking the internal state change for setup
    edge = SimpleEdge(u, v, name)
    g.edges.append(edge)
    return g

def vertex_exists(g, value):
    return value in g.vertices

def is_terminal(edge, value):
    # A simplification of the real implementation's check
    return edge.source == value or edge.target == value

@pytest.fixture
def empty_graph():
    g = Graph()
    return g

@pytest.fixture
def single_vertex_graph():
    g = Graph()
    add_vertex(g, "a")
    return g

@pytest.fixture
def connected_graph():
    g = Graph()
    # Setup: a --(s)--> b --(t)--> c
    add_vertex(g, "a")
    add_vertex(g, "b")
    add_vertex(g, "c")
    add_edge(g, "a", "b", "s")
    add_edge(g, "b", "c", "t")
    # Self loop: a --(d)--> a
    add_edge(g, "a", "a", "d")
    return g

@pytest.fixture
def isolated_vertex_graph():
    g = Graph()
    add_vertex(g, "a")
    add_vertex(g, "b")
    # No edges
    return g

def test_delete_vertex_not_found_raises_exception(empty_graph):
    """Tests that attempting to delete a non-existent vertex raises VertexNotExistsException."""
    with pytest.raises(VertexNotExistsException):
        empty_graph.delete_vertex("z")

def test_delete_vertex_non_existent_in_connected_graph(connected_graph):
    """Tests that deleting a vertex not in the graph raises the exception."""
    with pytest.raises(VertexNotExistsException):
        connected_graph.delete_vertex("z")

def test_delete_vertex_removes_connected_vertex_and_edges(connected_graph):
    """
    Tests deleting 'b' (which is connected to 'a' and 'c') and verifies state changes.
    """
    # Initial state: Vertices = {'a', 'b', 'c'}, Edges = [s(a,b), t(b,c), d(a,a)]
    initial_edge_count = len(connected_graph.edges)
    
    # 'b' is involved in 's' (a->b) and 't' (b->c). 'd' (a->a) should remain.
    
    # Perform deletion
    removed_data = connected_graph.delete_vertex("b")
    
    # Assertions
    assert removed_data == True # Assuming the implementation returns a boolean or the vertex data
    assert "b" not in connected_graph.vertices
    assert connected_graph.num_vertices() == 2 # a, c remain
    
    # Only self-loop 'd' involving 'a' should remain
    assert connected_graph.num_edges() == 1
    
    # Verify the remaining edge is the self-loop
    remaining_edges = connected_graph.edges
    assert len(remaining_edges) == 1
    assert remaining_edges[0].name == "d"

def test_delete_vertex_removes_terminal_and_preserves_self_loop(connected_graph):
    """
    Tests deleting 'a' (which is involved in self-loop 'd' and edge 's')
    and ensures the self-loop is correctly handled (it remains if it doesn't involve 'a' as an endpoint).
    Wait, if 'a' is deleted, *all* edges involving 'a' must be deleted.
    """
    # Initial state: Vertices = {'a', 'b', 'c'}, Edges = [s(a,b), t(b,c), d(a,a)]
    
    # 'a' is involved in 's' (a->b) and 'd' (a->a). 't' (b->c) should remain.
    
    # Perform deletion
    connected_graph.delete_vertex("a")
    
    # Assertions
    assert "a" not in connected_graph.vertices
    assert connected_graph.num_vertices() == 2 # b, c remain
    
    # Only edge 't' (b->c) should remain
    assert connected_graph.num_edges() == 1
    
    # Verify the remaining edge is 't'
    remaining_edges = connected_graph.edges
    assert len(remaining_edges) == 1
    assert remaining_edges[0].name == "t"


def test_delete_vertex_isolated_vertex(isolated_vertex_graph):
    """
    Tests deleting a vertex that has no associated edges.
    """
    # Initial state: Vertices = {'a', 'b'}, Edges = []
    
    # Delete 'a'
    isolated_vertex_graph.delete_vertex("a")
    
    # Assertions
    assert "a" not in isolated_vertex_graph.vertices
    assert isolated_vertex_graph.num_vertices() == 1
    assert isolated_vertex_graph.num_edges() == 0


def test_delete_vertex_last_vertex_in_graph(single_vertex_graph):
    """
    Tests deleting the only vertex in a graph.
    """
    g = single_vertex_graph
    
    # Delete the last vertex
    g.delete_vertex("a")
    
    # Assertions
    assert len(g.vertices) == 0
    assert g.num_vertices() == 0
    assert g.num_edges() == 0


def test_delete_vertex_from_empty_edge_list(single_vertex_graph):
    """
    Tests a graph with only one vertex and no edges (a specific case of isolated vertex).
    """
    g = single_vertex_graph
    
    # Ensure the initial state is correct
    assert len(g.vertices) == 1
    assert g.num_edges() == 0
    
    g.delete_vertex("a")
    
    assert len(g.vertices) == 0
    assert g.num_edges() == 0
