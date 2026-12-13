import pytest
from py_graph_t.Graph import Graph

# Since the implementation relies on 'SimpleEdge' having 'vertex_a' and 'vertex_b'
# which in turn have a 'value' attribute, we define a mock structure
# to ensure the tests are self-contained and runnable.
class MockVertex:
    def __init__(self, value):
        self.value = value

class MockSimpleEdge:
    def __init__(self, value_a, value_b):
        self.vertex_a = MockVertex(value_a)
        self.vertex_b = MockVertex(value_b)

@pytest.fixture
def graph_instance():
    """Provides a fresh Graph instance for each test."""
    return Graph()

def test_is_terminal_vertex_is_a(graph_instance):
    """Tests if is_terminal returns True when the vertex is vertex_a."""
    edge = MockSimpleEdge("A", "B")
    assert graph_instance.is_terminal(edge, "A") is True

def test_is_terminal_vertex_is_b(graph_instance):
    """Tests if is_terminal returns True when the vertex is vertex_b."""
    edge = MockSimpleEdge("A", "B")
    assert graph_instance.is_terminal(edge, "B") is True

def test_is_terminal_vertex_matches_neither(graph_instance):
    """Tests if is_terminal returns False when the vertex is neither terminal."""
    edge = MockSimpleEdge("A", "B")
    assert graph_instance.is_terminal(edge, "C") is False

def test_is_terminal_single_vertex_edge(graph_instance):
    """Tests a scenario where both terminals are the same (self-loop)."""
    edge = MockSimpleEdge("X", "X")
    assert graph_instance.is_terminal(edge, "X") is True
    assert graph_instance.is_terminal(edge, "Y") is False

def test_is_terminal_complex_values(graph_instance):
    """Tests with non-string or complex ID values."""
    edge = MockSimpleEdge(123, "data_node")
    assert graph_instance.is_terminal(edge, 123) is True
    assert graph_instance.is_terminal(edge, "data_node") is True
    assert graph_instance.is_terminal(edge, 456) is False
