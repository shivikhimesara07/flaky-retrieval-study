import pytest
from py_graph_t.Graph import Graph

# --- Mock Dependencies ---
# The function depends on SimpleEdge and the vertex objects it contains.
# We must define minimal structures to allow the tests to run.

class MockVertex:
    """A minimal stand-in for a vertex object."""
    def __init__(self, value):
        self.value = value

class MockSimpleEdge:
    """A minimal stand-in for SimpleEdge."""
    def __init__(self, vertex_a, vertex_b):
        # These must be objects that have a 'value' attribute
        self.vertex_a = vertex_a
        self.vertex_b = vertex_b

    def __repr__(self):
        return f"MockSimpleEdge(A={self.vertex_a.value}, B={self.vertex_b.value})"

# Note: Since Graph.is_terminal is an instance method, we need a Graph instance.
# We do not need to populate the graph structure for this specific method,
# but we need the class definition to call the method.

@pytest.fixture
def graph_instance():
    """Fixture to provide a Graph instance."""
    return Graph()

@pytest.mark.parametrize("test_edge, test_value, expected", [
    # Case 1: Value matches vertex_a
    (
        MockSimpleEdge(MockVertex("A"), MockVertex("B")),
        "A",
        True
    ),
    # Case 2: Value matches vertex_b
    (
        MockSimpleEdge(MockVertex("A"), MockVertex("B")),
        "B",
        True
    ),
    # Case 3: Value matches neither terminal
    (
        MockSimpleEdge(MockVertex("A"), MockVertex("B")),
        "C",
        False
    ),
    # Case 4: Edge vertices have complex/different values
    (
        MockSimpleEdge(MockVertex(123), MockVertex(456)),
        123,
        True
    ),
    # Case 5: Value matches vertex_a when vertices are identical
    (
        MockSimpleEdge(MockVertex("X"), MockVertex("X")),
        "X",
        True
    ),
    # Case 6: Value does not match when vertices are identical
    (
        MockSimpleEdge(MockVertex("X"), MockVertex("X")),
        "Y",
        False
    ),
])
def test_is_terminal_cases(graph_instance, test_edge, test_value, expected):
    """
    Tests the is_terminal method across various scenarios.
    Checks if the provided value matches either endpoint of the edge.
    """
    result = graph_instance.is_terminal(test_edge, test_value)
    assert result == expected
