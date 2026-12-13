import pytest
from py_graph_t.Graph import Graph

# --- Mock Classes for testing dependencies ---
# Since SimpleEdge and the Vertex class are not provided, we must mock them
# to ensure the test environment can run the logic defined in Graph.is_terminal.

class MockVertex:
    """A stand-in for the vertex object used in the graph."""
    def __init__(self, value):
        self.value = value

class MockEdge:
    """A stand-in for the SimpleEdge object."""
    def __init__(self, vertex_a, vertex_b):
        self.vertex_a = vertex_a
        self.vertex_b = vertex_b

# --- Pytest Fixtures ---

@pytest.fixture
def g():
    """Fixture providing an instance of the Graph class."""
    return Graph()

@pytest.fixture
def setup_edge():
    """Fixture providing a standard edge setup (A='1', B='2')."""
    v1 = MockVertex(value='1')
    v2 = MockVertex(value='2')
    edge = MockEdge(vertex_a=v1, vertex_b=v2)
    return edge

# --- Test Cases ---

def test_is_terminal_matches_vertex_a(g: Graph, setup_edge: MockEdge):
    """
    Test case where the input value matches the value of the first vertex (A).
    """
    # Check for '1', which is the value of vertex_a
    result = g.is_terminal(setup_edge, '1')
    assert result is True

def test_is_terminal_matches_vertex_b(g: Graph, setup_edge: MockEdge):
    """
    Test case where the input value matches the value of the second vertex (B).
    """
    # Check for '2', which is the value of vertex_b
    result = g.is_terminal(setup_edge, '2')
    assert result is True

def test_is_terminal_no_match(g: Graph, setup_edge: MockEdge):
    """
    Test case where the input value does not match either vertex.
    """
    # Check for '3', which is neither '1' nor '2'
    result = g.is_terminal(setup_edge, '3')
    assert result is False

def test_is_terminal_empty_string_match(g: Graph):
    """
    Test case where the input value matches an empty string endpoint.
    """
    # Setup edge where A is empty
    v_a = MockVertex(value='')
    v_b = MockVertex(value='test')
    edge = MockEdge(vertex_a=v_a, vertex_b=v_b)

    # Check for the empty string value
    result = g.is_terminal(edge, '')
    assert result is True

def test_is_terminal_all_vertices_match(g: Graph):
    """
    Test case where both endpoints have the same value (e.g., parallel edges 
    in a multigraph, though this structure supports it).
    """
    # Setup edge where A and B are the same
    v1 = MockVertex(value='duplicate')
    edge = MockEdge(vertex_a=v1, vertex_b=v1)

    # Check for the matching value
    result = g.is_terminal(edge, 'duplicate')
    assert result is True
