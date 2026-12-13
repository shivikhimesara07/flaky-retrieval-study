import pytest
from py_graph_t.Graph import Graph

# --- Mock Dependencies ---
# Since SimpleEdge and Vertex definitions are not provided, we must mock them
# to allow the tests to run successfully, matching the usage pattern:
# edge.vertex_a.value
class MockVertex:
    def __init__(self, value):
        self.value = value

class MockSimpleEdge:
    def __init__(self, vertex_a, vertex_b):
        # vertex_a and vertex_b must be objects that have a 'value' attribute
        self.vertex_a = MockVertex(vertex_a)
        self.vertex_b = MockVertex(vertex_b)

# --- Test Suite ---

@pytest.fixture
def graph():
    """Fixture to provide a clean Graph instance."""
    return Graph()

@pytest.fixture
def edge_ab():
    """Fixture to provide a standard edge (A -> B)."""
    return MockSimpleEdge("A", "B")

def test_is_terminal_is_true_when_value_matches_vertex_a(graph, edge_ab):
    """
    Test case 1: Check if the method returns True when the value matches the start vertex (A).
    """
    result = graph.is_terminal(edge_ab, "A")
    assert result is True

def test_is_terminal_is_true_when_value_matches_vertex_b(graph, edge_ab):
    """
    Test case 2: Check if the method returns True when the value matches the end vertex (B).
    """
    result = graph.is_terminal(edge_ab, "B")
    assert result is True

def test_is_terminal_is_false_when_value_is_not_a_terminal(graph, edge_ab):
    """
    Test case 3: Check if the method returns False when the value is unrelated to the edge.
    """
    result = graph.is_terminal(edge_ab, "C")
    assert result is False

def test_is_terminal_handles_self_loop_correctly(graph):
    """
    Test case 4: Test an edge where the start and end vertices are the same (a self-loop).
    If the vertex matches, it should be True.
    """
    loop_edge = MockSimpleEdge("X", "X")
    
    # Test matching the terminal vertex
    result_match = graph.is_terminal(loop_edge, "X")
    assert result_match is True
    
    # Test non-matching vertex
    result_no_match = graph.is_terminal(loop_edge, "Y")
    assert result_no_match is False

def test_is_terminal_handles_different_types_of_value_but_same_id(graph, edge_ab):
    """
    Test case 5: Ensure strict string comparison (assuming 'value' is always a string identifier).
    (Note: The current implementation relies on '==', which handles type comparison.)
    """
    # If the value was 'a' (int) and vertex_a was 'A' (str), it should be False
    # If the value was 'A' (str) and vertex_a was 1 (int), it should be False
    
    # We test the behavior when the input 'value' type is different from the stored value type
    # (This assumes that 'value' parameter in the method signature implies the type of identifier used)
    
    # Since the mock setup uses strings, this test verifies that the logic holds for the required type.
    result_type_mismatch = graph.is_terminal(edge_ab, 123) # 123 is not "A" or "B"
    assert result_type_mismatch is False
