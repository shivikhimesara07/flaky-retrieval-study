# __tests__/test_gen_Graph_is_terminal_N.py

import pytest
from py_graph_t.Graph import Graph

# --- Mock Classes ---
# Since SimpleEdge and the vertex objects are not provided, we must define
# minimal mock classes to satisfy the method signature requirements.

class MockVertex:
    """Represents a vertex with a value identifier."""
    def __init__(self, value):
        self.value = value

class MockSimpleEdge:
    """Represents a simple edge connecting two vertices."""
    def __init__(self, vertex_a, vertex_b):
        self.vertex_a = vertex_a
        self.vertex_b = vertex_b

# --- Test Cases ---

def test_is_terminal_when_vertex_matches_vertex_a():
    """
    Tests that is_terminal returns True when the provided value matches the
    identifier of the 'from' vertex (vertex_a).
    """
    # Setup: Create vertices and an edge
    v_a = MockVertex(value="A")
    v_b = MockVertex(value="B")
    edge = MockSimpleEdge(vertex_a=v_a, vertex_b=v_b)
    
    # Setup: Graph instance (though not strictly needed for this method, it is the context)
    graph = Graph()
    
    # Execution: Test case where the value matches v_a
    result = graph.is_terminal(edge, value="A")
    
    assert result is True

def test_is_terminal_when_vertex_matches_vertex_b():
    """
    Tests that is_terminal returns True when the provided value matches the
    identifier of the 'to' vertex (vertex_b).
    """
    # Setup: Create vertices and an edge
    v_a = MockVertex(value="A")
    v_b = MockVertex(value="B")
    edge = MockSimpleEdge(vertex_a=v_a, vertex_b=v_b)
    
    # Setup: Graph instance
    graph = Graph()
    
    # Execution: Test case where the value matches v_b
    result = graph.is_terminal(edge, value="B")
    
    assert result is True

def test_is_terminal_when_vertex_matches_neither_terminal():
    """
    Tests that is_terminal returns False when the provided value does not
    match either terminal vertex.
    """
    # Setup: Create vertices and an edge
    v_a = MockVertex(value="A")
    v_b = MockVertex(value="B")
    edge = MockSimpleEdge(vertex_a=v_a, vertex_b=v_b)
    
    # Setup: Graph instance
    graph = Graph()
    
    # Execution: Test case where the value is an external identifier ("C")
    result = graph.is_terminal(edge, value="C")
    
    assert result is False

def test_is_terminal_edge_is_self_loop_and_is_terminal():
    """
    Tests the edge case where an edge is a self-loop (v_a == v_b).
    The method should still correctly identify the single terminal point.
    """
    # Setup: Create a single vertex
    v_self = MockVertex(value="Z")
    
    # Setup: Create a self-loop edge
    edge = MockSimpleEdge(vertex_a=v_self, vertex_b=v_self)
    
    # Setup: Graph instance
    graph = Graph()
    
    # Execution: Test the self-loop case
    result = graph.is_terminal(edge, value="Z")
    
    assert result is True
    
def test_is_terminal_edge_is_self_loop_and_is_not_terminal():
    """
    Tests the edge case where an edge is a self-loop, but the provided
    value does not match the loop's vertex.
    """
    # Setup: Create a single vertex
    v_self = MockVertex(value="Z")
    
    # Setup: Create a self-loop edge
    edge = MockSimpleEdge(vertex_a=v_self, vertex_b=v_self)
    
    # Setup: Graph instance
    graph = Graph()
    
    # Execution: Test the non-matching self-loop case
    result = graph.is_terminal(edge, value="Q")
    
    assert result is False
