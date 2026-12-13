import pytest
from py_graph_t.Graph import Graph
from py_graph_t.edges.SimpleEdge import SimpleEdge
from py_graph_t.vertex.SimpleVertex import SimpleVertex

@pytest.fixture
def graph_instance():
    """Provides a basic Graph instance."""
    g = Graph()
    # Although we don't use g's internal methods, we need a graph context
    # if we were testing integration, but for direct method testing, we just need the object.
    return g

def create_edge(v_a_value, v_b_value):
    """Helper function to create a SimpleEdge instance."""
    vertex_a = SimpleVertex(v_a_value)
    vertex_b = SimpleVertex(v_b_value)
    # SimpleEdge constructor likely takes the vertices
    edge = SimpleEdge(vertex_a, vertex_b)
    return edge

def test_is_terminal_is_vertex_a(graph_instance):
    """Test case where the value matches the starting vertex (vertex_a)."""
    v_a = "A"
    v_b = "B"
    edge = create_edge(v_a, v_b)

    # Test 'A'
    result = graph_instance.is_terminal(edge, v_a)
    assert result is True

def test_is_terminal_is_vertex_b(graph_instance):
    """Test case where the value matches the ending vertex (vertex_b)."""
    v_a = "A"
    v_b = "B"
    edge = create_edge(v_a, v_b)

    # Test 'B'
    result = graph_instance.is_terminal(edge, v_b)
    assert result is True

def test_is_terminal_is_neither_vertex(graph_instance):
    """Test case where the value does not match either endpoint."""
    v_a = "A"
    v_b = "B"
    edge = create_edge(v_a, v_b)
    
    # Test a third, unrelated vertex 'C'
    result = graph_instance.is_terminal(edge, "C")
    assert result is False

def test_is_terminal_loop_edge(graph_instance):
    """Test case for a loop edge (A to A)."""
    v_a = "A"
    v_b = "A"
    edge = create_edge(v_a, v_b)

    # The single vertex 'A' must be terminal
    result = graph_instance.is_terminal(edge, v_a)
    assert result is True

def test_is_terminal_edge_with_non_string_values(graph_instance):
    """Test case using numeric values for vertices."""
    v_a = 100
    v_b = 200
    # Note: SimpleVertex constructor handles whatever input is given
    edge = create_edge(v_a, v_b)

    # Test matching A (100)
    result_a = graph_instance.is_terminal(edge, 100)
    assert result_a is True

    # Test matching B (200)
    result_b = graph_instance.is_terminal(edge, 200)
    assert result_b is True

    # Test non-matching value (e.g., 300)
    result_other = graph_instance.is_terminal(edge, 300)
    assert result_other is False
